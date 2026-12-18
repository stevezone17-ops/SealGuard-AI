from datetime import UTC, datetime, timedelta

from app.services.enhanced_alerts import EnhancedAlerts
from app.services.simulator import SimulationConfig, Simulator


def test_escalation_recovery_and_duplicate_grouping():
    start = datetime.now(UTC)
    sim = Simulator(SimulationConfig(seconds=60, noise=0), "fixture", start)
    sim.transition("start")
    engine = EnhancedAlerts()
    for tick in range(20):
        event = next(e for e in sim.step() if e.sensor_id == "pressure").model_copy(
            update={"value": 160.0}
        )
        engine.contact(event, event.event_time)
        engine.observe(event)
        engine.observe(event)
    assert len(engine.history) == 1
    incident = next(iter(engine.history.values()))
    assert incident["priority"] == "high" and len(incident["priority_history"]) == 1
    for value in (144.0, 143.0, 120.0, 120.0):
        event = event.model_copy(
            update={
                "sequence": event.sequence + 1,
                "event_time": event.event_time + timedelta(seconds=1),
                "value": value,
            }
        )
        engine.contact(event, event.event_time)
        engine.observe(event)
    assert incident["resolved_at"] is not None
