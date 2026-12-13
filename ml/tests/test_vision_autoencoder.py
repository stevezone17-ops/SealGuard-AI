import pytest

torch = pytest.importorskip("torch")
from ml.vision.autoencoder import Autoencoder, normal_threshold  # noqa: E402


def test_reconstruction_and_normal_threshold():
    image = torch.rand(2, 3, 31, 29)
    model = Autoencoder()
    assert model(image).shape == image.shape
    assert model.anomaly_map(image).shape == (2, 31, 29)
    model.scores(image).mean().backward()
    assert normal_threshold([1, 2, 3]) == 3
