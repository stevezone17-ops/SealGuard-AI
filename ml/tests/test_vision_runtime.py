import pytest

torch = pytest.importorskip("torch")

from ml.vision.runtime import VisionConfig, save_checkpoint  # noqa: E402


def test_cpu_seed_and_checkpoint(tmp_path):
    config = VisionConfig(device="cpu")
    assert config.initialize().type == "cpu"
    model = torch.nn.Linear(2, 1)
    config.initialize()
    assert torch.equal(model.weight, torch.nn.Linear(2, 1).weight)
    path = tmp_path / "weights.pt"
    save_checkpoint(path, model)
    assert torch.equal(torch.load(path, weights_only=True)["weight"], model.weight)
