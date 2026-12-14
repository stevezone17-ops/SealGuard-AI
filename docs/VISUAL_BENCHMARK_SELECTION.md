# Official metal_nut development selection

The stable seed-42 partition used 176 normal training images and 44 normal
validation images. All runs used the installed CPU build, batch size four and
five epochs for trainable models. ResNet18 was frozen. PatchCore built a
normal-only bank using seeded sampling and exact nearest-neighbor scoring.

The autoencoder resolution was selected on normal validation reconstruction.
Mean absolute error was 0.03350 at 128 pixels and 0.02961 at 224 pixels.
The 224-pixel autoencoder was selected as the default spatial candidate
before held-out scoring. A lower normal reconstruction error provides no
direct estimate of defect discrimination. The other three families remained
frozen comparators at 128 pixels.

| Frozen candidate | Image cutoff | Pixel cutoff |
| --- | ---: | ---: |
| cnn-128-5 | 0.592707 | Unavailable |
| autoencoder-224-5 | 0.0330601 | 0.468064 |
| features-128-5 | 0.112869 | Unavailable |
| patchcore-128-5 | 0.780592 | 0.780592 |

Cutoffs are higher empirical 95th percentiles, with strict greater-than
decisions. Image-level normal validation exceedance was 2 of 44 for each
candidate. Pixel cutoffs use the per-image maxima on normal validation data.
Smoothing was frozen at zero. Official defect labels and masks were excluded
from model fitting, resolution selection and threshold selection.
