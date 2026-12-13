# Validation baselines

`python -m ml.experiments.baseline` runs most-frequent and prior dummies.
Both have the same predicted classes at their default decisions. The
table uses validation data. Held-out outcomes are reserved until freeze.

| Dataset | Target | Macro F1 | Unseen validation class |
| --- | --- | ---: | --- |
| AI4I | Machine failure | 0.4943 | None |
| Hydraulic | Cooler | 0.0000 | 100 |
| Hydraulic | Valve | 0.1959 | None |
| Hydraulic | Internal pump leakage | 0.2572 | None |
| Hydraulic | Accumulator | 0.1232 | None |

Macro F1 averages classes with validation support. Confusion matrices
also include classes observed in training. Class-level metrics use null
when undefined. Binary score reports include ROC AUC and average
precision when both classes are present in validation.
