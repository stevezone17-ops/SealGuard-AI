from ml.datasets.registry import data_root, datasets, write_json


def test_local_storage_is_configurable(monkeypatch, tmp_path):
    monkeypatch.setenv("SEALGUARD_DATA_ROOT", str(tmp_path))
    assert data_root() == tmp_path
    assert set(datasets()) == {"hydraulic", "ai4i", "mvtec", "oring"}
    write_json(data_root() / "reports" / "probe.json", {"ok": True})
    assert (tmp_path / "reports" / "probe.json").read_text().strip().endswith("}")
