# Transfer learning

Use the torchvision ResNet18 IMAGENET1K_V1 enum. ResNet18 has a smaller
CPU footprint than ResNet50. Standardize RGB channels using the ImageNet
mean and standard deviation. Preserve inspection geometry and extract
layers 2 and 3. Align, concatenate and L2-normalize descriptors. The
global baseline uses nearest normal pooled embedding distance.

Torchvision distributes its source under BSD-3-Clause. Published weights
may carry terms from their training data. Keep weights in the local torch
cache and review the terms for any redistribution. Software tests instantiate
random weights explicitly. [Torchvision model and weight terms](https://docs.pytorch.org/vision/main/models.html)
Verified local weight SHA-256 f37072fd47e89c5e827621c5baffa7500819f7896bbacec160b1a16c560e07ec. Source https://download.pytorch.org/models/resnet18-f37072fd.pth.
