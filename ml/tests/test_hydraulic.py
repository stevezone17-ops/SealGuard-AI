from zipfile import ZipFile

import numpy as np
import pytest
from ml.datasets import hydraulic
from ml.datasets.acquisition import extract_zip, sha256


def test_zip_rejects_traversal(tmp_path):
    archive = tmp_path / "source.zip"
    with ZipFile(archive, "w") as stream:
        stream.writestr("../outside.txt", "fixture")
    assert len(sha256(archive)) == 64
    with pytest.raises(ValueError, match="Unsafe"):
        extract_zip(archive, tmp_path / "output")
    assert not (tmp_path / "outside.txt").exists()


def test_cycle_alignment(monkeypatch, tmp_path):
    monkeypatch.setattr(hydraulic, "CHANNELS", {"TS1": (1, "°C")})
    (tmp_path / "profile.txt").write_text("100\t100\t0\t130\t0\n20\t90\t1\t115\t1\n")
    np.savetxt(tmp_path / "TS1.txt", np.arange(120).reshape(2, 60), delimiter="\t")
    cycles = hydraulic.load(tmp_path, expected_cycles=2)
    assert cycles.labels.loc[2, "pump_leakage"] == 1
    assert cycles.signals["TS1"][1, 0] == 60
    with pytest.raises(ValueError, match="profile"):
        hydraulic.load(tmp_path)
