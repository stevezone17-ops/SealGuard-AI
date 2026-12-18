# Frozen model compatibility

AI4I XGBoost: binary class1 native TreeSHAP raw margin. Hydraulic valve DecisionTreeClassifier:73/80/90/100 exact path differences in class-probability space, reference root weighted training class frequencies; this is NOT SHAP. Pump-leakage XGBoost:0/1/2 native multiclass TreeSHAP raw margins. Classes explicitly selected with target_class query or stored predicted class; per-class caches remain scoped. Input order and frozen StandardScaler are preserved.

Cooler DecisionTreeClassifier remains withheld because100was absent in training; accumulator RandomForestClassifier remains withheld for insufficient predictive performance; hydraulic LOF is unsupported for class attributions. No missing-class explanation or retraining is invented. These are model explanation compatibility findings, not additional physical validation. See EXPLANATION_EVALUATION.md.
