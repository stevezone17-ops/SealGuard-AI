import pytest

torch = pytest.importorskip("torch")
from ml.vision.features import FrozenFeatures, feature_distance  # noqa: E402


def test_feature_shapes_without_weight_download():
    net = FrozenFeatures(weights=None)
    image = torch.rand(1, 3, 64, 64)
    assert net(image).shape == (1, 384, 8, 8)
    vector = net.embedding(image)
    assert feature_distance(vector, vector).item() == 0
