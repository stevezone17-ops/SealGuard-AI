# Model explanations

Run `python -m ml.evaluation.explain` to explain the selected AI4I model
using a fixed validation sample of 512 records. Global permutation
importance reports the mean decrease in average precision across three
permutations per transformed feature. XGBoost returns exact TreeSHAP
contributions for 16 examples, with an additive check in raw margin space.
The method reports an empty local result for unsupported estimators.

The global plot and machine-readable local explanations stay in the local
reports directory. Explanations are tied to the configured development
model and are descriptive rather than causal.
