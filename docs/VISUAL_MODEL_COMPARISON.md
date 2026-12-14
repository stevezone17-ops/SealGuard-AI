# Official MVTec AD metal_nut benchmark

Four frozen candidates were evaluated on all 115 official test images. The
partition contains 93 anomalies and 22 normals. Thresholds were fixed before
scoring. Latency is median CPU model scoring time and excludes image decoding,
checkpoint loading and response encoding. Development seconds include normal
validation scoring. Pixel AUROC and AP use 65,536 fixed score bins over [0, 2]
on all native-resolution pixels. IoU and Dice use exact thresholded overlap.
The orientation and global-feature baselines produce image scores only.

| Candidate | Image AUROC | Image AP | Precision | Recall | F1 | FPR | FNR | Pixel AUROC | Pixel AP | IoU | Dice | Median ms | Development s | Artifact bytes |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| cnn-128-5 | 0.8211 | 0.9506 | 1.0000 | 0.2903 | 0.4500 | 0.0000 | 0.7097 | — | — | — | — | 60.6666 | 89.1250 | 29259 |
| autoencoder-224-5 | 0.2380 | 0.6802 | 0.4000 | 0.0215 | 0.0408 | 0.1364 | 0.9785 | 0.6761 | 0.1568 | 0.0000 | 0.0000 | 15.4327 | 51.6880 | 28997 |
| features-128-5 | 0.7561 | 0.9340 | 0.9556 | 0.4624 | 0.6232 | 0.0909 | 0.5376 | — | — | — | — | 28.6563 | 12.3590 | 11449752 |
| patchcore-128-5 | 0.9472 | 0.9884 | 1.0000 | 0.7419 | 0.8519 | 0.0000 | 0.2581 | 0.9073 | 0.5749 | 0.0226 | 0.0442 | 219.3880 | 14.1880 | 17472152 |

## Defect-class recall

| Candidate | Bent (25) | Color (22) | Flip (23) | Scratch (23) |
| --- | ---: | ---: | ---: | ---: |
| cnn-128-5 | 12.0% | 13.6% | 82.6% | 8.7% |
| autoencoder-224-5 | 0.0% | 9.1% | 0.0% | 0.0% |
| features-128-5 | 24.0% | 13.6% | 100.0% | 47.8% |
| patchcore-128-5 | 80.0% | 77.3% | 82.6% | 56.5% |

PatchCore ranked highest on image and pixel metrics. It missed about 26% of
test anomalies at the frozen operating point, and scratch recall was 56.5%.
Its pixel ranking was substantially stronger than its binary overlap. The
normal-only pixel threshold yielded very sparse detected regions. The
autoencoder selected by normal reconstruction error had weak image ranking
and zero mask overlap. Normal reconstruction performance did not predict
anomaly discrimination. No thresholds or models were retuned on the test set.

Each run produced local ROC, precision-recall, score and confusion plots plus
error identifiers. Spatial models produced local native-resolution heatmaps
and masks for the first image in each test category.

## Artifact SHA-256

- cnn-128-5 20494ecb4932ab11685e5cb344efb76dbc6a956c3d6533251d2c2cdeced9cc09
- autoencoder-224-5 4bc2f5bced2ce2590df04d86886e7ab1660d89daa0c6bf6b7215253dc392de95
- features-128-5 4086f3e982912aa8b266e0011c906f7aaf8f3f1a74850e3ae86750284ba40ca8
- patchcore-128-5 c7dad7b08b4cc70e2326905e9d934dfed3dc1104de144be0c492ae8db5fdeacb
