import hashlib

import joblib
import pytest
from ml.inference.registry import _deserialize, directory, load_model


def test_digest_verified_before_deserializing(monkeypatch, tmp_path):
    monkeypatch.setenv("SEALGUARD_DATA_ROOT", str(tmp_path))
    directory().mkdir()
    candidate = tmp_path / "candidate"
    joblib.dump({"a": 1}, candidate)
    digest = hashlib.sha256(candidate.read_bytes()).hexdigest()
    path = directory() / f"ai4i-{digest}.joblib"
    candidate.rename(path)
    assert load_model("ai4i", {"artifact_sha256": digest}) == {"a": 1}
    first = load_model("ai4i", {"artifact_sha256": digest})
    assert first is load_model("ai4i", {"artifact_sha256": digest})
    assert first == load_model("ai4i", {"artifact_sha256": digest}, cache=False)
    assert _deserialize.cache_info().maxsize == 4
    path.write_bytes(b"altered")
    with pytest.raises(ValueError, match="checksum"):
        load_model("ai4i", {"artifact_sha256": digest})
