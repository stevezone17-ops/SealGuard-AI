import pytest

torch = pytest.importorskip("torch")
from ml.vision.cnn import OrientationCNN  # noqa: E402


def test_orientation_objective():
    model = OrientationCNN()
    inputs = torch.rand(2, 3, 32, 32)
    scores = model.scores(inputs)
    assert scores.shape == (2,)
    scores.mean().backward()
    assert model.features[0].weight.grad.isfinite().all()
