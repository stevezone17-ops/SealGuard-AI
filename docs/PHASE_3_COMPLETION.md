# Phase 3 engineering record

The branch starts from the merged Phase 2 implementation at `6de4eac`.
Both UCI archive and extracted-file hashes matched their manifests.
The split assignment hashes and output row counts matched. AI4I
contains 6,000 training, 2,000 validation and 2,000 test records.
Hydraulic contains 1,323 training, 441 validation and 441 test cycles.

| Push | Scope | Verified commit |
| ---: | --- | --- |
| 1 | Experiment infrastructure | 026c99c |
| 2 | Baselines and evaluation | 8e9a498 |
| 3 | AI4I classifiers | 5e8de11 |
| 4 | Hydraulic classifiers | 4eff021 |
| 5 | Split robustness | 1bea0f3 |
| 6 | Novelty detectors | 3fbe08b |
| 7 | Search and selection | e3842ac |
| 8 | Calibration and decision policy | 412cbaf |
| 9 | Explainability | 3c99cb1 |
| 10 | Frozen evaluation and artifact registry | d96e555 |
| 11 | Inference API and dashboard | 6cba4e4 |
| 12 | Regression coverage and reproduction | Enclosing commit and PR |

Development experiments used expanding folds or the original validation
partition. The raw AI4I label and native-rate hydraulic features were
preserved. The held-out partition was opened for evaluation after
freezing artifact bytes and decision thresholds. AI4I achieved 0.8709
held-out macro F1, 0.7600 average precision and 0.00884 Brier score.
Validation permutation importance was highest for mechanical power
and tool wear. Those features track AI4I generator rules.

- [Architecture](ML_ARCHITECTURE.md)
- [Baseline metrics](BASELINE_RESULTS.md)
- [AI4I candidates](AI4I_PREDICTIVE_MAINTENANCE.md)
- [Hydraulic candidates](HYDRAULIC_CLASSIFICATION.md)
- [Split sensitivity](HYDRAULIC_ROBUSTNESS.md)
- [Novelty detector comparison](ANOMALY_DETECTION.md)
- [Model selection protocol](MODEL_SELECTION.md)
- [Calibration protocol](MODEL_CALIBRATION.md)
- [Explanation methodology](ML_EXPLAINABILITY.md)
- [Held-out metrics, artifact sizes and timings](MODEL_COMPARISON.md)
- [Registry and artifact trust boundary](MODEL_REGISTRY.md)
- [Prediction endpoints](API_USAGE.md)
- [Reproduction commands](ML_TRAINING_GUIDE.md)

Valve and pump leakage predictions are available as controlled-rig
benchmarks. Cooler and accumulator remain evaluation-only. No visual
models were trained. A Phase 4 visual benchmark requires licensed,
validated visual data and separate approval. This work supports
research evaluation and provides no field validation.

## Verification

Local checks passed with 30 ML and data tests, 11 backend tests,
9 frontend unit tests and 4 Edge journeys, including Axe checks in
the existing navigation smoke tests. Ruff lint and formatting, ESLint,
TypeScript, and the production frontend build passed. Real AI4I,
hydraulic and anomaly requests returned versioned predictions.
Git uses Schannel, and the frontend production dependency audit
reported zero vulnerabilities. Generated artifacts are ignored.
