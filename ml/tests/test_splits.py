from pathlib import Path

import pandas as pd
import pytest
from ml.datasets.split import Assignment, audit, chronological, grouped, official
from ml.datasets.visual import Sample


def test_chronological_assignment_and_group_integrity():
    rows = chronological(pd.DataFrame({"label": range(10)}, index=range(1, 11)))
    assert [item.split for item in rows] == ["train"] * 6 + ["validation"] * 2 + ["test"] * 2
    mapping = grouped("ABCDEFGHIJ", 42)
    assert mapping == grouped(reversed("ABCDEFGHIJ"), 42)
    with pytest.raises(ValueError, match="Group"):
        audit([Assignment("a", "train", "specimen1", {}), Assignment("b", "test", "specimen1", {})])


def test_official_holdout_and_duplicate_rejection():
    def sample(identifier, split, digest):
        return Sample(
            identifier, "fixture", split, "good", Path(identifier), None, (10, 10), 3, digest
        )

    images = [sample("a", "train", "1"), sample("b", "train", "2"), sample("c", "test", "3")]
    result = official(images, 42)
    assert result[-1].split == "test"
    assert {item.split for item in result[:2]} == {"train", "validation"}
    with pytest.raises(ValueError, match="Group"):
        official(images + [sample("d", "test", "2")], 42)
