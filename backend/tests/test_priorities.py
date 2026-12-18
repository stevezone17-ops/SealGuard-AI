from app.services.priorities import prioritize


def test_research_priority_is_explained_and_recovery_preserved():
    base = {"rule": "pressure", "state": "open", "evidence": {"value": 210}}
    assert prioritize(base)["priority"] == "critical"
    assert prioritize({**base, "state": "resolved"})["priority"] == "informational"
    assert prioritize({**base, "rule": "communication_loss"})["priority"] == "medium"
    assert prioritize({**base, "evidence": {}})["priority"] == "low"
