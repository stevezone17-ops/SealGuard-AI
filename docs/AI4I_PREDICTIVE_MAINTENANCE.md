# AI4I machine failure classification

Run `python -m ml.training.classifiers ai4i` using the dependencies in
`ml/requirements-models.txt`. The program compares logistic regression,
decision tree, random forest, RBF support vector classification and XGBoost.
Each candidate uses balanced training sample weights and the Phase 2
training-only predictor transformation. No partition is oversampled.

The publisher's 27 aggregate and mode disagreements are retained. Mode
indicators, record and product identifiers are excluded from predictors.
The six raw inputs and two physical derived quantities reflect the
synthetic generator. Thresholds and benchmark metrics require field
validation before operational use.

## Measured validation performance

| Model | Macro F1 | Balanced accuracy | Average precision |
| --- | ---: | ---: | ---: |
| logistic | 0.6132 | 0.8444 | 0.3068 |
| tree | 0.7124 | 0.8899 | 0.6801 |
| forest | 0.8452 | 0.7667 | 0.8176 |
| svm | 0.7205 | 0.8397 | 0.6092 |
| xgboost | 0.8636 | 0.8636 | 0.7968 |
