import pandas as pd
from ml.analysis.explore import ai4i_eda, development_count
from ml.datasets import ai4i


def test_exploration_reserves_tail(monkeypatch, tmp_path):
    frame = pd.DataFrame(
        {
            **{column: range(10) for column in ai4i.NUMERIC},
            **{column: [0] * 6 + [1] * 4 for column in [ai4i.TARGET, *ai4i.MODES]},
        }
    )
    monkeypatch.setattr(ai4i, "load", lambda _: frame)
    results = ai4i_eda(tmp_path, tmp_path)
    assert results["development_rows"] == development_count(10) == 6
    assert results["positive"][ai4i.TARGET] == 0
    assert (tmp_path / "relationships.png").is_file()
