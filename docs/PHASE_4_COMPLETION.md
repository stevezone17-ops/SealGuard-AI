# Phase 4 engineering record

## Status

The software supports normal-only training, frozen evaluation and local
image inspection. Full Phase 4 acceptance remains blocked on licensed
images and measured performance. Phase 5 readiness is pending. This
independent portfolio has no company-specific validation.

| Readiness item | Observed state |
| --- | --- |
| Previous phase | PR 3 merged at 65c75dc. Main quality gates passed. Twelve development commits are present. |
| Phase 3 artifacts | AI4I macro F1 0.870913 and AP 0.760005. Validation Brier 0.014016 before and 0.009545 after sigmoid calibration. Mechanical power and tool wear lead permutation importance. TreeSHAP uses the raw margin. Cooler condition 100 absent from training. 27 AI4I disagreements retained. |
| Runtime | Intel i5-12450HX, 15.7 GiB usable RAM, 82.7 GiB free disk. RTX 3050 Laptop with 6144 MiB VRAM. Python 3.12.3, PyTorch 2.8.0+cpu, torchvision 0.23.0+cpu. CPU inference verified. |
| Acquisition | MVTec publisher form pending. License CC BY-NC-SA 4.0. Original O-ring collection pending. |
| Real-data validation | Image counts, dimensions, actual defect classes, duplicates, mask coverage and quality findings unavailable. |
| Training | Official pretrained ResNet18 verified. No visual model fitted to industrial data. |
| Evaluation | Image and pixel metrics, per-class results, false-alarm behavior, resource usage and deployment latency unavailable for real data. |
| Inspection | Dashboard and API verified with unavailable state. Local synthetic checkpoint produced actual API scores, heatmap and mask during testing. No validated industrial artifact is installed. |

## Milestone history

| Push | Implementation | Commit | Real-data status |
| ---: | --- | --- | --- |
| 1 | Hardware and experiment runtime | feb2a28 | CPU verified |
| 2 | Licensed acquisition and archive import | ddc2d5c | Publisher action pending |
| 3 | Quality and annotation validation | b38be42 | Fixture verified |
| 4 | PyTorch loaders and partitions | 62612cf | Fixture verified |
| 5 | Normal-only orientation CNN | 00b8991 | Training blocked |
| 6 | Convolutional autoencoder | 28f428d | Training blocked |
| 7 | Frozen multi-scale feature extraction | ffbafec | Official weights verified |
| 8 | PatchCore-inspired memory bank | 92ed768 | Industrial bank blocked |
| 9 | Native-coordinate localization | 3192253 | Ground-truth evaluation blocked |
| 10 | Bounded development and thresholds | ed3077d | Industrial optimization blocked |
| 11 | Heatmaps and overlays | d2ae56c | Fixture verified |
| 12 | Freeze, registry and held-out evaluation | 0a545d9 | Benchmark evaluation blocked |
| 13 | Upload API and dashboard | b629d2d | Industrial inference blocked |
| 14 | Regression tests, CI and reproduction | Enclosing commit | Local verification below |

## Verification and reproduction

Local checks passed for 42 ML/data tests, 13 backend tests, 9 frontend unit
tests and 6 desktop/mobile Edge browser tests including Axe. Ruff lint and
format, ESLint, TypeScript and the production build passed. One initial
desktop Phase 3 inference check timed out under concurrent local load. The
baseline rerun and final suite passed. CI uses CPU wheels and synthetic
fixtures, without downloading benchmark images or pretrained weights.

The [training guide](VISION_TRAINING_GUIDE.md) contains exact startup,
acquisition, training and evaluation commands. The [model comparison](VISUAL_MODEL_COMPARISON.md)
records unavailable metrics. The [architecture](VISION_ARCHITECTURE.md),
[CNN](CNN_BASELINE.md), [autoencoder](AUTOENCODER_ANOMALY_DETECTION.md),
[feature extractor](TRANSFER_LEARNING.md), [patch bank](PATCHCORE_IMPLEMENTATION.md),
[localization](DEFECT_LOCALIZATION.md), [visual explanations](VISUAL_EXPLAINABILITY.md),
[registry](VISUAL_MODEL_REGISTRY.md) and [inspection API](VISUAL_INSPECTION_API.md)
describe the implementation and scientific scope. Full native-resolution
pixel ranking allocates memory proportional to all test pixels. Peak RAM
and runtime for the publisher collection remain unmeasured.
