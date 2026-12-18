# Expanded frozen-model attribution evaluation

No retraining or held-out tuning. Runner: python -m ml.explainability.acceptance_evaluate. Eight validation observations per supported hydraulic class; exact repeats.

|Target/class|Space|8-row duration ms|max additivity error|Repeatable|
|---|---|---:|---:|---|
|hydraulic-valve/73|class_probability|196.922|0.000000000|True|
|hydraulic-valve/80|class_probability|181.987|0.000000000|True|
|hydraulic-valve/90|class_probability|181.083|0.000000000|True|
|hydraulic-valve/100|class_probability|188.429|0.000000000|True|
|hydraulic-pump-leakage/0|raw_margin|171.622|0.000001371|True|
|hydraulic-pump-leakage/1|raw_margin|158.137|0.000000805|True|
|hydraulic-pump-leakage/2|raw_margin|164.297|0.000001132|True|

AI4I:16observations x5bounded changes (air/process temperature+.1K, torque+.1Nm, speed+1rpm, wear+1min),80comparisons. Max attribution change 1.7411277294158936; max raw margin change 1.803647518157959; minimum absolute-attribution rank Spearman 0.6606060606060605; max additivity error 1.9073486328125e-06; predicted-class changes0. This exposes local attribution instability despite unchanged classes; it is not a general robustness guarantee. Baseline/reference and preprocessing remain frozen.
