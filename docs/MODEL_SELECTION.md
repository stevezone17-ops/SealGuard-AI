# Development model selection

Run `python -m ml.training.selection ai4i` and repeat with `hydraulic`.
Two configurations per family are compared over three expanding training
folds with an eight-record gap. Single-class training folds are skipped.
Each fit learns preprocessing within the fold. The best configuration per
family is trained on the original training block, then scored on validation.

Utility averages macro F1 and balanced accuracy. For binary outcomes with
both classes present it gives average precision half the weight. A utility
difference of at most 0.005 favors a simpler family in the configured order.
Local reports include fold scores, parameters, elapsed time and batch latency.
Novelty methods are ranked on validation average precision, with MCC as a
tie breaker. The original held-out partition is reserved for final evaluation.
