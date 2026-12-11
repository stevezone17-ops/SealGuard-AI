# Feature engineering

Hydraulic features summarize each original cycle independently at its native
rate. They include moments, quantiles, RMS, peak range, sum of squared
measurements divided by sampling rate, and a least-squares slope per second.
For channels faster than 1 Hz, report the largest non-DC FFT bin as a
descriptive feature. One-second channels receive time-domain features.
Constant signals use finite default moment values. Virtual CE, CP and SE
are excluded by default because they may encode a target-linked quantity.
For sequence experiments, group arrays by rate and retain cycle labels and
the channel order with each array.

AI4I uses an explicit six-column predictor allowlist. Temperature difference
uses process minus air temperature in kelvin. Mechanical power in watts
multiplies torque by angular speed in radians per second. The transformer
learns median imputation, standardization and category encoding on training
rows. Unknown types at transformation time receive zero one-hot values.
