from datetime import UTC, datetime

from app.services.alerts import Alerts
from app.services.simulator import SimulationConfig, Simulator


def test_alert_deduplication_and_resolution():
    simulator = Simulator(SimulationConfig(noise=0), "alerts", datetime.now(UTC))
    simulator.transition("start")
    pressure = simulator.step()[0]
    alerts = Alerts()
    for _ in range(5):
        alerts.observe(pressure.model_copy(update={"value": 160}))
    assert len(alerts.history) == 1
    alert = next(iter(alerts.history.values()))
    assert alert["resolved_at"] is None
    alerts.observe(pressure)
    assert alert["resolved_at"] == pressure.event_time
