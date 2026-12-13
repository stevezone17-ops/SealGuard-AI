# Hydraulic component classification

Run `python -m ml.training.classifiers hydraulic` to compare component
classifiers on the original chronological train and validation splits.
Cycle identifiers are checked against the split manifest. Labels are
encoded from the sorted classes in training and decoded to the original
publisher values. Reports include the documented class domain and mark
partial training coverage, even if an omitted class is absent from a
particular validation partition.

Cooler condition 100 is absent in training, so the deployed inventory
should mark this target experimental. The stability flag is experimental
context. Physical signals can strongly track controlled operating states.
CE, CP and SE remain excluded because they could encode operating
conditions through virtual measurements. One controlled rig cannot
establish field performance or seal failure prediction.

## Measured validation macro F1

| Target | Logistic | Tree | Forest | SVM | XGBoost |
| --- | ---: | ---: | ---: | ---: | ---: |
| accumulator | 0.0512 | 0.0121 | 0.2105 | 0.0310 | 0.0150 |
| cooler | 0.2423 | 0.4947 | 0.2423 | 0.5000 | 0.2439 |
| pump_leakage | 0.5349 | 0.8432 | 0.7206 | 0.4685 | 0.8601 |
| valve | 0.3595 | 0.9290 | 0.8920 | 0.1739 | 0.7983 |
