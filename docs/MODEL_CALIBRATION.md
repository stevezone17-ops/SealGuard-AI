# Calibration and decision thresholds

Run `python -m ml.evaluation.calibration`. Sigmoid calibration uses
out-of-fold predictions from expanding windows of the original training
partition. Validation compares raw and calibrated Brier score and log
loss and records reliability curve coordinates.

Thresholds use illustrative false-negative to false-positive cost ratios
of five for elevated risk and two for high risk. Equality triggers
the higher category. Values outside observed training ranges prompt
insufficient evidence. The same development validation partition was
used for model selection and threshold selection, so final evaluation
is required for an independent assessment. AI4I provides a synthetic
benchmark. These thresholds have no certified safety interpretation.
