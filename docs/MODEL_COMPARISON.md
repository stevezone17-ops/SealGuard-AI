# Frozen held-out comparison

| Model | Family | Macro F1 | Balanced accuracy | Artifact bytes | Train seconds | Single prediction ms |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| ai4i | xgboost | 0.8709 | 0.8569 | 19388 | 0.621 | 14.997 |
| ai4i-anomaly | one_class_svm | 0.6645 | 0.6257 | 20969 | 0.435 | 14.643 |
| hydraulic-cooler | tree | 0.0000 | 0.0000 | 6725 | 0.258 | 2.952 |
| hydraulic-valve | tree | 0.6869 | 0.7500 | 7226 | 0.162 | 2.560 |
| hydraulic-pump-leakage | xgboost | 0.5592 | 0.6667 | 34212 | 1.324 | 4.043 |
| hydraulic-accumulator | forest | 0.0348 | 0.2500 | 197200 | 1.345 | 10.988 |
| hydraulic-anomaly | local_outlier_factor | 0.3992 | 0.5000 | 893713 | 0.076 | 4.038 |

Cooler testing contains an unsupported class and the two known classes cannot
cover the documented domain. Accumulator performance declined substantially
on held-out data. Review both results as experimental evidence. The anomaly
targets are binary novelty definitions for each benchmark. Timings describe
one local Windows run with serialized model loading excluded.
