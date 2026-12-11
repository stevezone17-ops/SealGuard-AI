# MVTec AD manual import

MVTec AD is released under CC BY-NC-SA 4.0. A noncommercial academic or
independent educational demonstration can use the dataset under those
terms. Credit MVTec and the benchmark authors. Redistribution requires
attribution and ShareAlike for adaptations, among the license conditions.
For portfolio use that may be commercial, ask the publisher first. Keep
images and derived examples local by default.

Choose metal_nut for annular geometry, rotated capture and surface defects.
The component is a metal fastener. Its material, defects and capture
conditions provide no evidence of elastomer seal inspection performance.
The publisher paper reports 220 normal training images and 115 test images.
At 700×700 RGB pixels per image plus 93 single-channel masks, decoded
payload is about 0.54 GB. The publisher landing page currently presents
a download form. Full archive reports place it at roughly 5.3 GB compressed.
The development drive had 89.2 GB free at review. Publisher acquisition
is pending form access and approval if only the full archive is offered.

Request the metal_nut category from the official page. Extract or copy only
that category into `data/raw/mvtec/metal_nut`, retaining its `train`,
`test` and `ground_truth` subdirectories. Run `python -m ml.datasets.visual`
from the repository root. It verifies readable PNGs and mask correspondence,
and records content hashes in a local manifest.

- [Publisher and license](https://www.mvtec.com/research-teaching/datasets/mvtec-ad)
- [Dataset paper](https://www.mvtec.com/fileadmin/Redaktion/mvtec.com/company/research/datasets/mvtec_ad.pdf)
- [Full archive size reference](https://github.com/rluetken-dev/industrial-visual-anomaly-detection-model/blob/main/docs/DatasetDocumentation.md)
