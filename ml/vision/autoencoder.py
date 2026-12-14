import torch
from torch import nn
from torch.nn import functional as F


class Autoencoder(nn.Module):
    def __init__(self, latent_channels=16):
        super().__init__()
        self.encoder = nn.Sequential(
            nn.Conv2d(3, 12, 5, stride=2, padding=2),
            nn.ReLU(),
            nn.Conv2d(12, latent_channels, 3, stride=2, padding=1),
            nn.ReLU(),
        )
        self.decoder = nn.Sequential(
            nn.ConvTranspose2d(latent_channels, 12, 4, stride=2, padding=1),
            nn.ReLU(),
            nn.ConvTranspose2d(12, 3, 4, stride=2, padding=1),
            nn.Sigmoid(),
        )

    def forward(self, image):
        reconstruction = self.decoder(self.encoder(image))
        return reconstruction[..., : image.size(-2), : image.size(-1)]

    def anomaly_map(self, image):
        return F.l1_loss(self(image), image, reduction="none").mean(1)

    def scores(self, image):
        return self.anomaly_map(image).mean((-2, -1))


def normal_threshold(scores, false_alarm_rate=0.05):
    values = torch.as_tensor(scores, dtype=torch.float64)
    if values.ndim != 1 or not len(values) or not values.isfinite().all():
        raise ValueError("Finite normal validation scores required")
    if not 0 < false_alarm_rate < 1:
        raise ValueError("Invalid target false alarm rate")
    return torch.quantile(values, 1 - false_alarm_rate, interpolation="higher").item()
