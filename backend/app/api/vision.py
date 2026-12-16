import asyncio
import base64
import io
import os
import re
import sys
import time
from uuid import uuid4

from fastapi import APIRouter, Depends, HTTPException, Request
from PIL import Image, ImageOps, UnidentifiedImageError
from starlette.concurrency import run_in_threadpool

from app.api.auth import research_inference
from app.api.predictions import ROOT, read_json

router = APIRouter(prefix="/api/v1/vision", tags=["vision"])
gate = asyncio.Semaphore(1)
LIMIT = int(os.getenv("SEALGUARD_VISION_MAX_BYTES", "5242880"))
PIXELS = 4_000_000
MODEL = re.compile(r"(autoencoder|patchcore|features|cnn)-(128|224|256)-([1-9]|1\d|20)")


def inventory(request):
    base = request.app.state.settings.data_root / "models/vision"
    return {
        p.parent.name: read_json(p)
        for p in base.glob("*/evaluation.json")
        if MODEL.fullmatch(p.parent.name) and (p.parent / "model.pt").is_file()
    }


@router.get("/status")
def status(request: Request):
    return {"available": bool(inventory(request)), "domain": "metal_nut"}


@router.get("/models")
def models(request: Request):
    return {"models": sorted(inventory(request))}


@router.get("/models/{identifier}")
def info(request: Request, identifier: str):
    result = inventory(request).get(identifier)
    if not result:
        raise HTTPException(404)
    return result


def png(image):
    stream = io.BytesIO()
    image.save(stream, format="PNG")
    return "data:image/png;base64," + base64.b64encode(stream.getvalue()).decode()


def inspect_bytes(request, payload, identifier):
    try:
        with Image.open(io.BytesIO(payload), formats=["JPEG", "PNG", "WEBP"]) as original:
            if original.width * original.height > PIXELS:
                raise HTTPException(413)
            original.load()
            image = original.convert("RGB")
    except Image.DecompressionBombError:
        raise HTTPException(413) from None
    except (UnidentifiedImageError, OSError, ValueError):
        raise HTTPException(415) from None
    evidence = inventory(request).get(identifier)
    if not evidence:
        raise HTTPException(503)
    if str(ROOT) not in sys.path:
        sys.path.insert(0, str(ROOT))
    try:
        from ml.vision.evaluate import directory, load_frozen, predict
        from ml.vision.explain import explain
        from ml.vision.localization import regions, restore
        from torchvision.transforms.functional import to_tensor

        path = directory(request.app.state.settings.data_root, identifier)
        model, card = load_frozen(path)
        if evidence["artifact_sha256"] != card["artifact_sha256"]:
            raise ValueError("Evaluation artifact mismatch")
        res = card["config"]["resolution"]
        tensor = to_tensor(ImageOps.pad(image, (res, res), Image.Resampling.BILINEAR))[None]
        started = time.perf_counter()
        score, field = predict(model, card, tensor)
        result = {
            "inspection_id": uuid4().hex,
            "model_id": identifier,
            "version": card["artifact_sha256"],
            "dimensions": image.size,
            "score": score,
            "threshold": card["threshold"],
            "decision": "Anomaly detected by model"
            if score > card["threshold"]
            else "No anomaly detected by model",
            "latency_ms": (time.perf_counter() - started) * 1000,
            "regions": [],
            "limitations": "Research benchmark only. Seal inspection is unvalidated.",
        }
        if field is not None:
            mapped = restore(field, image.size, res, card["smoothing_sigma"])
            mask, boxes = regions(mapped, card["pixel_threshold"])
            explanation = explain(image, mapped, max(card["pixel_threshold"], 1e-8), card["family"])
            result.update(
                regions=boxes,
                explanation_metadata={
                    "method": "patch-distance anomaly map"
                    if card["family"] == "patchcore"
                    else "reconstruction-error map",
                    "model_digest": card["artifact_sha256"],
                    "image_coordinates": "original image pixels after inverse padding",
                    "threshold_source": "frozen development threshold",
                    "artifact_retention": "Images are returned for this request, not retained in history",
                    "limitations": "Highlighted regions are not validated defect classes or precise segmentation.",
                },
                overlay=png(explanation["overlay"]),
                heatmap=png(explanation["heatmap"]),
                mask=png(Image.fromarray(mask)),
                heatmap_scale={
                    **explanation["scale_metadata"],
                    "legend_png": png(explanation["legend"]),
                    "pixel_threshold": float(card["pixel_threshold"]),
                },
            )
        return result
    except (OSError, KeyError, ValueError, RuntimeError, ImportError):
        raise HTTPException(503) from None


@router.post("/inspect", dependencies=[Depends(research_inference)])
async def inspect(request: Request, model: str = ""):
    if gate.locked():
        raise HTTPException(429)
    async with gate:
        payload = bytearray()
        async for chunk in request.stream():
            if len(payload) + len(chunk) > LIMIT:
                raise HTTPException(413)
            payload.extend(chunk)
        return await run_in_threadpool(inspect_bytes, request, payload, model)
