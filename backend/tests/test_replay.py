from datetime import UTC, datetime, timedelta

from app.services.replay import replay


def test_replay_preserves_cycle_sampling_rate(tmp_path):
    (tmp_path / "FS1.txt").write_text(" ".join(str(i) for i in range(600)) + "\n")
    start = datetime.now(UTC)
    records = list(replay(tmp_path, 1, "FS1", start, "fixture"))
    assert len(records) == 600
    assert records[1].event_time - records[0].event_time == timedelta(seconds=0.1)
    assert records[1].sample_hz == 10
    assert records[1].unit == "L/min"
    assert records[1].provenance == "uci_hydraulic_replay"
