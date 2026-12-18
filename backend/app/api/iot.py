import asyncio
import json
import logging
from contextlib import asynccontextmanager, suppress
from datetime import UTC, datetime, timedelta
from threading import BoundedSemaphore
from typing import Literal
from uuid import uuid4

from fastapi import APIRouter, Depends, HTTPException, Query, Request
from fastapi.responses import StreamingResponse
from pydantic import BaseModel, ConfigDict, Field, ValidationError

from app.schemas.telemetry import SENSORS
from app.services.jobs import run_once
from app.services.mqtt import TOPIC, MQTTTransport
from app.services.postgres_telemetry import PostgresTelemetry
from app.services.simulator import Scenario, SimulationConfig, Simulator
from app.services.telemetry import Ingestion
from app.services.telemetry_store import TelemetryStore, statistics
from app.services.twin import snapshot


def research_only(request: Request):
    if request.app.state.database is not None:
        raise HTTPException(404)


router = APIRouter(prefix="/api/v1/iot", tags=["iot"], dependencies=[Depends(research_only)])


@asynccontextmanager
async def iot_runtime(app):
    service = app.state.iot
    settings = app.state.settings
    if app.state.database and settings.iot_workspace_id and settings.iot_allowed_assets:
        from app.services.enhanced_alerts import EnhancedAlerts

        service.alerts = EnhancedAlerts(
            settings.iot_silence_seconds,
            settings.iot_recovery_samples,
            settings.iot_alert_cooldown_seconds,
        )
        service.repository = PostgresTelemetry(
            app.state.database, settings.iot_workspace_id, frozenset(settings.iot_allowed_assets)
        )
    elif app.state.database is None and settings.environment != "test":
        service.repository = TelemetryStore(settings.data_root / "iot" / "telemetry.sqlite3")
        service.repository.prune(settings.iot_retention_days)
    loop = asyncio.get_running_loop()
    transport = None
    if settings.mqtt_enabled and (app.state.database is None or service.repository is not None):
        pending = BoundedSemaphore(service.queue.maxsize)

        def deliver(topic, payload):
            try:
                service.enqueue(topic, payload)
            finally:
                pending.release()

        def receive(topic, payload):
            if not pending.acquire(blocking=False):
                service.counters["handoff_drop"] += 1
                return
            loop.call_soon_threadsafe(deliver, topic, payload)

        transport = MQTTTransport(receive)
        transport.start()
    app.state.iot_transport = transport
    consumer = asyncio.create_task(service.consume())
    watchdog = asyncio.create_task(watch_silence(service))
    worker_stopping = asyncio.Event()
    worker = (
        asyncio.create_task(job_worker(app.state.database, worker_stopping))
        if app.state.database and settings.embedded_job_worker
        else None
    )
    try:
        yield
    finally:
        task = app.state.simulation_task
        if task:
            task.cancel()
            with suppress(asyncio.CancelledError):
                await task
        if transport:
            transport.close()
        await service.queue.join()
        consumer.cancel()
        watchdog.cancel()
        for task in (consumer, watchdog):
            with suppress(asyncio.CancelledError):
                await task
        if worker:
            worker_stopping.set()
            await worker
        if app.state.database:
            app.state.database.close()


async def watch_silence(service):
    tick = 0
    while True:
        service.alerts.scan(datetime.now(UTC))
        if tick % 20 == 0 and isinstance(service.repository, PostgresTelemetry):
            ids = {asset for asset, _ in service.latest}
            states = {asset: snapshot(service.asset(asset)) for asset in ids}
            incidents = [dict(row) for row in service.alerts.history.values()]
            try:
                await asyncio.to_thread(service.repository.persist_monitor, states, incidents)
            except Exception:
                service.counters["monitor_write_error"] += 1
                logging.getLogger(__name__).warning("Persistent monitor write failed")
        tick += 1
        await asyncio.sleep(0.25)


async def job_worker(database, stopping):
    while not stopping.is_set():
        try:
            active = await asyncio.to_thread(run_once, database)
        except Exception:
            logging.getLogger(__name__).warning("Job worker database unavailable")
            active = False
        with suppress(TimeoutError):
            await asyncio.wait_for(stopping.wait(), timeout=0.1 if active else 2)


@router.get("/status")
@router.get("/health")
async def status(request: Request):
    service = request.app.state.iot
    transport = getattr(request.app.state, "iot_transport", None)
    return {
        "transport": "mqtt" if transport else "in_process",
        "connected": transport.ready.is_set() if transport else True,
        "reconnections": transport.reconnections if transport else 0,
        "last_reconnect_ms": transport.last_reconnect_ms if transport else None,
        "queue_depth": service.queue.qsize(),
        "counters": dict(service.counters),
        "mean_ingestion_ms": sum(service.latencies) / len(service.latencies)
        if service.latencies
        else None,
    }


@router.get("/assets")
async def assets(request: Request):
    return {"assets": sorted({asset for asset, _ in request.app.state.iot.latest})}


@router.get("/assets/{asset_id}")
async def asset(request: Request, asset_id: str):
    records = request.app.state.iot.asset(asset_id)
    if not records:
        raise HTTPException(404)
    return {"asset_id": asset_id, "measurements": records, "twin": snapshot(records)}


@router.get("/assets/{asset_id}/sensors")
async def sensors(request: Request, asset_id: str):
    await asset(request, asset_id)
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
                timestamp = datetime.now(UTC).isoformat()
                data = [
                    {"streamed_at": timestamp, **record.model_dump(mode="json")}
                    for record in service.latest.values()
                ]
                yield f"data: {json.dumps(data, allow_nan=False)}\n\n"
                await asyncio.sleep(1)
        finally:
            service.streams -= 1

    return StreamingResponse(
        events(), media_type="text/event-stream", headers={"Cache-Control": "no-store"}
    )


def install_iot(app):
    settings = app.state.settings
    app.state.iot = Ingestion(
        silence_seconds=settings.iot_silence_seconds, recovery_samples=settings.iot_recovery_samples
    )
    app.state.simulator = None
    app.state.simulation_task = None
    app.include_router(router)


@router.get("/model-compatibility")
def compatibility():
    return {
        "state": "unsupported_input",
        "models": ["ai4i", "hydraulic"],
        "reason": "Synthetic snapshots lack benchmark feature and sampling contracts.",
    }


@router.get("/alerts")
async def list_alerts(request: Request):
    return {"alerts": list(reversed(request.app.state.iot.alerts.history.values()))}


@router.post("/alerts/{identifier}/acknowledge")
async def acknowledge(request: Request, identifier: str):
    if request.app.state.settings.environment != "development":
        raise HTTPException(403)
    alert = request.app.state.iot.alerts.history.get(identifier)
    if alert is None:
        raise HTTPException(404)
    alert["acknowledged"] = True
    return alert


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


class SimulationControl(BaseModel):
    model_config = ConfigDict(extra="forbid")
    action: Literal["start", "pause", "resume", "stop", "reset", "inject"]
    config: SimulationConfig = Field(default_factory=SimulationConfig)
    speed: float = Field(default=1, ge=0.25, le=4)
    scenario: Scenario = Scenario.NORMAL


async def simulate(app, simulator, speed):
    service = app.state.iot
    transport = getattr(app.state, "iot_transport", None)
    publisher = MQTTTransport() if transport else None
    if publisher:
        publisher.start()
    announced = False
    try:
        if publisher:
            await asyncio.to_thread(publisher.ready.wait, 3)
        while simulator.state in {"running", "paused"}:
            if publisher and publisher.ready.is_set() and not announced:
                for index in range(simulator.config.assets):
                    publisher.publish_event(
                        f"hydraulic-{index + 1:03d}", simulator.run_id, "simulation_started"
                    )
                announced = True
            if simulator.state == "running":
                elapsed = simulator.tick / simulator.config.sample_hz
                simulator.start = datetime.now(UTC) - timedelta(seconds=elapsed)
                for event in simulator.step():
                    if publisher:
                        if not publisher.publish(event):
                            service.counters["transport_drop"] += 1
                    else:
                        service.enqueue(
                            f"{TOPIC}/{event.asset_id}/telemetry", event.model_dump_json().encode()
                        )
            await asyncio.sleep(1 / (simulator.config.sample_hz * speed))
    finally:
        if publisher:
            publisher.close()


@router.get("/simulation")
def simulation_status(request: Request):
    simulator = request.app.state.simulator
    return {
        "state": simulator.state if simulator else "idle",
        "run_id": simulator.run_id if simulator else None,
    }


@router.post("/simulation")
async def control(request: Request):
    app = request.app
    if app.state.settings.environment != "development":
        raise HTTPException(403)
    if request.headers.get("content-type", "").split(";")[0].strip().lower() != "application/json":
        raise HTTPException(415)
    body = bytearray()
    async for chunk in request.stream():
        if len(body) + len(chunk) > 4096:
            raise HTTPException(413)
        body.extend(chunk)
    try:
        payload = SimulationControl.model_validate_json(body)
    except ValidationError:
        raise HTTPException(422) from None
    simulator = app.state.simulator
    task = app.state.simulation_task
    if payload.action in {"start", "reset"}:
        if task and not task.done():
            if payload.action == "start":
                raise HTTPException(409)
            task.cancel()
            with suppress(asyncio.CancelledError):
                await task
        app.state.simulator = None
        app.state.simulation_task = None
        if payload.action == "start":
            simulator = Simulator(payload.config, uuid4().hex, datetime.now(UTC))
            simulator.transition("start")
            app.state.simulator = simulator
            app.state.simulation_task = asyncio.create_task(simulate(app, simulator, payload.speed))
    elif simulator:
        try:
            if payload.action == "inject":
                simulator.inject(payload.scenario)
            else:
                simulator.transition(payload.action)
        except ValueError:
            raise HTTPException(409) from None
    else:
        raise HTTPException(409)
    return simulation_status(request)
