from datetime import UTC, datetime

from app.services.simulator import Scenario, SimulationConfig, Simulator


def test_seeded_lifecycle_and_fault_injection():
    simulator = Simulator(SimulationConfig(assets=2), "test", datetime(2026, 1, 1, tzinfo=UTC))
    simulator.transition("start")
    first = simulator.step()
    assert len(first) == 18
    simulator.transition("pause")
    assert not simulator.step()
    simulator.transition("resume")
    simulator.inject(Scenario.LINK)
    assert not simulator.step()
    simulator.transition("stop")
    simulator.reset()
    simulator.transition("start")
    assert simulator.step() == first
