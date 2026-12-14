import asyncio
import json
from contextlib import asynccontextmanager, suppress

from fastapi import APIRouter, HTTPException, Query, Request
from fastapi.responses import StreamingResponse

from app.schemas.telemetry import SENSORS
from app.services.mqtt import MQTTTransport
from app.services.telemetry import Ingestion
from app.services.telemetry_store import TelemetryStore, statistics

router = APIRouter(prefix="/api/v1/iot", tags=["iot"])


@asynccontextmanager
async def iot_runtime(app):
    service = app.state.iot
    settings = app.state.settings
    if settings.environment != "test":
        service.repository = TelemetryStore(settings.data_root / "iot" / "telemetry.sqlite3")
        service.repository.prune(settings.iot_retention_days)
    loop = asyncio.get_running_loop()
    transport = None
    if app.state.settings.mqtt_enabled:
        transport = MQTTTransport(
            lambda topic, payload: loop.call_soon_threadsafe(service.enqueue, topic, payload)
        )
        transport.start()
    app.state.iot_transport = transport
    consumer = asyncio.create_task(service.consume())
    try:
        yield
    finally:
        if transport:
            transport.close()
        await service.queue.join()
        consumer.cancel()
        with suppress(asyncio.CancelledError):
            await consumer


@router.get("/status")
@router.get("/health")
def status(request: Request):
    service = request.app.state.iot
    transport = getattr(request.app.state, "iot_transport", None)
    return {
        "transport": "mqtt" if transport else "in_process",
        "connected": transport.ready.is_set() if transport else True,
        "queue_depth": service.queue.qsize(),
        "counters": dict(service.counters),
        "mean_ingestion_ms": sum(service.latencies) / len(service.latencies)
        if service.latencies
        else None,
    }


@router.get("/assets")
def assets(request: Request):
    return {"assets": sorted({asset for asset, _ in request.app.state.iot.latest})}


@router.get("/assets/{asset_id}")
def asset(request: Request, asset_id: str):
    records = request.app.state.iot.asset(asset_id)
    if not records:
        raise HTTPException(404)
    return {"asset_id": asset_id, "measurements": records}


@router.get("/assets/{asset_id}/sensors")
def sensors(request: Request, asset_id: str):
    asset(request, asset_id)
    return {key: {"component": value[0], "unit": value[1]} for key, value in SENSORS.items()}


@router.get("/stream")
async def stream(request: Request):
    service = request.app.state.iot
    if service.streams >= 8:
        raise HTTPException(429)
    service.streams += 1

    async def events():
        try:
            for _ in range(60):
                if await request.is_disconnected():
                    break
                data = [record.model_dump(mode="json") for record in service.latest.values()]
                yield f"data: {json.dumps(data, allow_nan=False)}\n\n"
                await asyncio.sleep(1)
        finally:
            service.streams -= 1

    return StreamingResponse(
        events(), media_type="text/event-stream", headers={"Cache-Control": "no-store"}
    )


def install_iot(app):
    app.state.iot = Ingestion()
    app.include_router(router)


@router.get("/runs")
def runs(request: Request):
    repository = request.app.state.iot.repository
    return {"runs": repository.runs() if repository else []}


@router.get("/assets/{asset_id}/telemetry")
def history(
    request: Request,
    asset_id: str,
    sensor: str,
    minutes: int = Query(60, ge=1, le=1440),
    limit: int = Query(500, ge=1, le=1000),
    before: str | None = Query(None, max_length=80),
):
    if sensor not in SENSORS:
        raise HTTPException(422)
    repository = request.app.state.iot.repository
    try:
        events, cursor = (
            repository.query(asset_id, sensor, minutes, limit, before) if repository else ([], None)
        )
    except ValueError:
        raise HTTPException(422) from None
    return {"events": events, "before": cursor}


@router.get("/assets/{asset_id}/statistics")
def summarize(
    request: Request, asset_id: str, sensor: str, minutes: int = Query(60, ge=1, le=1440)
):
    events = history(request, asset_id, sensor, minutes, 1000, None)["events"]
    return {"unit": SENSORS[sensor][1], **statistics(events)}
