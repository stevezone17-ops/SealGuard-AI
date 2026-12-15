from datetime import UTC, datetime, timedelta

from app.schemas.telemetry import ReceivedTelemetry
from app.services.simulator import SimulationConfig, Simulator
from app.services.telemetry_store import TelemetryStore, statistics


def test_restart_order_pages_and_deduplication(tmp_path):
    path = tmp_path / "iot.sqlite"
    store = TelemetryStore(path)
    sim = Simulator(SimulationConfig(noise=0), "store", datetime.now(UTC) - timedelta(seconds=5))
    sim.transition("start")
    first, second = [ReceivedTelemetry(event=sim.step()[0]) for _ in range(2)]
    assert store.write([second, first, first]) == 2
    restored = TelemetryStore(path)
    records, cursor = restored.query("hydraulic-001", "pressure", limit=1)
    assert records == [second]
    records, _ = restored.query("hydraulic-001", "pressure", before=cursor)
    assert records == [first]
    assert statistics([first, second])["mean"] == 120
    old = first.model_copy(update={"ingested_at": datetime.now(UTC) - timedelta(days=7)})
    old = old.model_copy(update={"event": old.event.model_copy(update={"run_id": "old"})})
    assert store.write([old]) == 1
    restored.prune(1)
    assert restored.query("hydraulic-001", "pressure")[0] == [first, second]
