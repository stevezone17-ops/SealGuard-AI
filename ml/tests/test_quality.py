from pathlib import Path

import numpy as np
import pandas as pd
from ml.datasets.hydraulic import HydraulicCycles
from ml.datasets.visual import Sample
from ml.validation.quality import Quality, check_hydraulic, check_visual


def test_nonfinite_cycle_count_and_constant_warning():
    quality = Quality("hydraulic", "fixture")
    check_hydraulic(
        HydraulicCycles(
            pd.DataFrame(index=[1, 2]),
            {
                "A": np.array([[1, 1], [2, 2]]),
                "B": np.array([[1, np.nan], [2, 3]]),
            },
        ),
        quality,
    )
    report = quality.result()
    assert report["invalid_records"] == 1
    assert report["status"] == "failed"
    assert report["warnings"]


def test_duplicate_bytes_crossing_splits_are_invalid():
    quality = Quality("mvtec", "fixture")
    samples = [
        Sample(split, "metal_nut", split, "good", Path(split), None, (2, 2), 3, "same")
        for split in ("train", "test")
    ]
    check_visual(samples, quality)
    assert quality.result()["invalid_records"] == 2
