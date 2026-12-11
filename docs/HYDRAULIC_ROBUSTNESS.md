# Hydraulic coverage and robustness

The primary benchmark is unchanged. A separate developmental analysis
uses expanding windows over the original training partition. The report
records the original cycle IDs, each fold checksum and its class support.
Early single-class folds cannot fit supervised candidates. Cooler class
100 is absent throughout this development block. No asset or run groups
are available, so these folds do not estimate independent field transfer.

A channel-level sensitivity analysis removes inputs from PS1, PS2, PS3,
PS4 and FS1 in a separate tree comparison on the original validation block.
The acquisition data and primary feature matrix are preserved. A score
change can reflect loss of physical signal as well as sensitivity to
discontinuities.

Run `python -m ml.evaluation.robustness` to reproduce the report.

| Validation target | All allowed channels | Excluding five flagged channels |
| --- | ---: | ---: |
| Cooler | 0.4947 | 0.4913 |
| Valve | 0.9290 | 0.3322 |
| Pump leakage | 0.8432 | 0.5224 |
| Accumulator | 0.0121 | 0.2117 |

Values are macro F1. Channel sensitivity varies considerably by target.
