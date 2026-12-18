# Measured test coverage

2026-12-18 final local run: **116 passed, 6 skipped**, 118.62 seconds, plus the
subsequently added secret-scanner regression separately passed. Coverage.py 7.18.0,
pytest-cov 7.1.0, Hypothesis 6.177.1. Both backend/tests and ml/tests were included,
with `--cov=backend/app --cov=ml --cov-branch`. No production source was excluded.
The raw ml denominator includes its test files. `scripts/coverage-summary.py`
separates those files explicitly; the production-only results below are the
acceptance figures. The earlier114test raw totals are superseded for coverage.

| Scope | Statements | Branches |
| --- | --- | --- |
| Backend production | 2201 / 2864 (76.85%) | 413 / 714 (57.84%) |
| ML production including data/CV/explanations | 1354 / 1867 (72.52%) | 282 / 512 (55.08%) |
| Combined production | 3555 / 4731 (75.14%) | 695 / 1226 (56.69%) |

Raw per-file evidence: ignored `data/phase9-security/coverage-final.json` and
production-only summary JSON. CLI/benchmark
paths and several failure branches remain untested; no 100% claim is made.
Six broker-dependent cases skipped in this run; the final separate real-broker
security run passed seven tests with no skips, including three interruptions.

Frontend: 17 tests passed. V8 coverage for loaded files is 85.82% lines,
76.68% branches, 72.14% functions, including test files. Unimported pages are
absent from that denominator; these are not whole-frontend coverage figures.
Frontend evidence: `data/phase9-security/frontend-coverage.log`.

These measurements include performance/observability changes. Automated coverage
does not substitute for the deferred human accessibility review.

Selected production modules (covered / total):

| Module | Statements | Branches |
| --- | --- | --- |
| Authentication | 133 / 148 | 18 / 26 |
| Workspaces | 78 / 108 | 11 / 22 |
| Vision API | 81 / 86 | 13 / 18 |
| Diagnostic service | 58 / 59 | 23 / 26 |
| Recommendation API | 114 / 119 | 21 / 26 |
| Enhanced alerts | 55 / 64 | 18 / 24 |
| Telemetry | 67 / 74 | 15 / 18 |
| Dataset acquisition | 25 / 80 | 2 / 26 |
| Visual dataset | 58 / 63 | 17 / 22 |
| Tree explanations | 32 / 35 | 11 / 14 |
| Hydraulic explanations | 53 / 56 | 17 / 20 |
| PatchCore | 41 / 45 | 10 / 14 |

Acquisition and CLI paths remain prominent coverage gaps.
