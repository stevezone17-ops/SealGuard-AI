# Model evaluation protocol

Use the original chronological partition for the primary benchmark.
Fit every learned preprocessing step, including any fold-local
transformation, strictly inside its training partition. Validate with
model comparisons that emphasize macro F1, balanced accuracy and
minority precision and recall. Report class support and distinguish
undefined scores from observed zero scores.

Report unavailable training classes and examine alternatives using
development data. Keep the final test partition separate from selection,
calibration and explanation design. Use the same test assignments for
the frozen candidate and any predeclared baseline comparison.
See the [scikit-learn evaluation documentation](https://scikit-learn.org/stable/modules/model_evaluation.html).
