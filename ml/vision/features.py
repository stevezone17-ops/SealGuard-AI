import torch
from torch import nn
from torch.nn import functional as F
from torchvision.models import ResNet18_Weights, resnet18


class FrozenFeatures(nn.Module):
    def __init__(self, weights=ResNet18_Weights.IMAGENET1K_V1):
        super().__init__()
        net = resnet18(weights=weights)
        self.first = nn.Sequential(
            net.conv1, net.bn1, net.relu, net.maxpool, net.layer1, net.layer2
        )
        self.second = net.layer3
        self.requires_grad_(False)
        self.eval()
        self.register_buffer("mean", torch.tensor([0.485, 0.456, 0.406]).view(1, 3, 1, 1))
        self.register_buffer("std", torch.tensor([0.229, 0.224, 0.225]).view(1, 3, 1, 1))

    @torch.inference_mode()
    def forward(self, image):
        low = self.first((image - self.mean) / self.std)
        high = F.interpolate(
            self.second(low), size=low.shape[-2:], mode="bilinear", align_corners=False
        )
        return F.normalize(torch.cat((low, high), dim=1), dim=1)

    def embedding(self, image):
        return F.normalize(self(image).mean((-2, -1)), dim=1)


def feature_distance(embeddings, normal_reference):
    return torch.cdist(embeddings, normal_reference).amin(1)
