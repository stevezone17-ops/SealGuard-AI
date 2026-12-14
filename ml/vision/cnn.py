"""Self-supervised orientation recognition on normal square inputs."""

import torch
from torch import nn
from torch.nn import functional as F


class OrientationCNN(nn.Module):
    def __init__(self):
        super().__init__()
        self.features = nn.Sequential(
            nn.Conv2d(3, 16, 3, padding=1),
            nn.BatchNorm2d(16),
            nn.ReLU(),
            nn.MaxPool2d(2),
            nn.Conv2d(16, 32, 3, padding=1),
            nn.BatchNorm2d(32),
            nn.ReLU(),
            nn.AdaptiveAvgPool2d((2, 2)),
            nn.Flatten(),
        )
        self.head = nn.Sequential(nn.Dropout(0.1), nn.Linear(128, 4))

    def forward(self, image):
        return self.head(self.features(image))

    def scores(self, image):
        losses = []
        for turn in range(4):
            logits = self(image.rot90(turn, (-2, -1)))
            label = torch.full((len(image),), turn, device=image.device)
            losses.append(F.cross_entropy(logits, label, reduction="none"))
        return torch.stack(losses).mean(0)
