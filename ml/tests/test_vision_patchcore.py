from types import SimpleNamespace

import pytest

torch = pytest.importorskip("torch")
from ml.vision.patchcore import PatchCore  # noqa: E402


def test_normal_only_bank():
    class Batches(list):
        dataset = SimpleNamespace(split="train")

    images = torch.zeros(1, 3, 4, 4)
    batches = Batches([{"image": images, "defect": ["good"]}])
    model = PatchCore(torch.nn.Identity(), capacity=4, ratio=1)
    model.build(batches)
    assert model.bank.shape == (4, 3)
    assert model.scores(images).item() == 0
    assert model.scores(images + 1).item() > 0
    batches.dataset.split = "test"
    with pytest.raises(ValueError):
        model.build(batches)
