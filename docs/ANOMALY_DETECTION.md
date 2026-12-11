# Industrial novelty detection

`python -m ml.training.anomaly` compares Isolation Forest, One-Class SVM
and Local Outlier Factor in novelty mode. Hydraulic normal means valve
condition 100, independent of the other controlled component labels.
AI4I normal means aggregate machine failure is zero. Only normal training
samples are used to fit the transformations and detectors.

Greater scores indicate greater statistical novelty. The validation
threshold minimizes illustrative cost with missed anomalies weighted
five times a false alarm. Local reports contain normal and anomalous
score quantiles, confusion matrices and ranking performance. Scores
have no probability or seal defect interpretation.

| Validation average precision | Isolation Forest | One-Class SVM | Local Outlier Factor |
| --- | ---: | ---: | ---: |
| AI4I | 0.1346 | 0.3486 | 0.0858 |
| Hydraulic valve | 0.2411 | 0.4020 | 0.4388 |

On memory-constrained hosts, pass `ai4i` and `hydraulic` in separate runs.
