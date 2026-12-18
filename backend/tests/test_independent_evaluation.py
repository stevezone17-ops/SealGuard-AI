from datetime import UTC, datetime

from app.evaluation.independent import frozen_baseline, metrics


def test_frozen_baseline_and_event_matching():
    engine, digest = frozen_baseline()
    assert len(digest) == 64 and engine().silence.total_seconds() == 8
    result = metrics({"pressure": [False, True, False]}, [], datetime.now(UTC))
    assert result["fn"] == 1 and result["fp"] == 0
