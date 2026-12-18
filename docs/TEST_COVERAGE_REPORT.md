# Measured test coverage

2026-12-18 local run: **114 passed, 6 skipped**, 235.52 seconds. Coverage.py 7.18.0,
pytest-cov 7.1.0, Hypothesis 6.177.1. Both backend/tests and ml/tests were included,
with `--cov=backend/app --cov=ml --cov-branch`. No source lines were excluded.

| Scope | Statements | Branches |
| --- | --- | --- |
| Backend | 2158 / 2820 (76.52%) | 405 / 706 (57.37%) |
| ML including data/CV/explanations | 1868 / 2393 (78.06%) | 314 / 548 (57.30%) |
| Combined | 4026 / 5213 (77.23%) | 719 / 1254 (57.34%) |

Raw per-file evidence: ignored `data/phase9-security/coverage.json`. CLI/benchmark
paths and several failure branches remain untested; no 100% claim is made.
Six broker-dependent cases skipped in this run; separate real-broker security
run passed six tests with one default-project restart experiment skipped.

Frontend: 17 tests passed. V8 coverage for loaded files is 85.82% lines,
76.68% branches, 72.14% functions, including test files. Unimported pages are
absent from that denominator; these are not whole-frontend coverage figures.
Frontend evidence: `data/phase9-security/frontend-coverage.log`.

These measurements precede performance/observability changes. Final regression
must rerun the affected suites and report any changed scope. Automated coverage
does not substitute for the deferred human accessibility review.
