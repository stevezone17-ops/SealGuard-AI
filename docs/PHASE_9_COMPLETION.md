# Phase 9 engineering completion

Independent research work on feature/phase9-security-testing-optimization, based
on Phase 8 d8b645b449106b5548e1b6b035b76dcc1c3987e0. PRs 8/9 remain draft and
unmerged. No public deployment, database reset, credential reset, volume deletion,
dataset/model commit, frozen-model retraining or Phase 10 work was performed.

## Verified development pushes

Each milestone was reviewed, tested, committed, pushed immediately and compared
with git ls-remote. This report is delivered by milestone8; its own hash is
recorded in the Phase 9 PR metadata to avoid a self-referential commit hash.

| Milestone | Verified commit |
| --- | --- |
| 1 — security baseline | 829d1141871bb2cf6bfdf3ff494fe5bcf1f7bcba |
| 2 — authentication/authorization | 5d7fefd53ef7d7a6c1ebf4891c5b8c53456d8a4e |
| 3 — telemetry/model/image security | 3c746a4a45da66f547b99ec6fd3eb425d26b1e19 |
| 4 — backup/restore | dd1fcc02ff7cdec2a97929b5760624011d8d91d2 |
| 5 — properties/coverage/failures | 2e5003ac05f76b60ca1f1ece04b3e8a93bba0d08 |
| 6 — measured optimization | 51d40f12099d11470db0dc8da90720011849f857 |
| 7 — frontend/observability/CI | cfde062e5f23224f279400801a5808a0e1bfab28 |
| 8 — final verification | See Phase 9 PR final verification commit |

Additional verified security fix:
c9e6f76184699bfb736d6c16948f0703ba1f108b upgrades Torch/torchvision and verifies
frozen visual output equivalence. Exact original milestone commit subjects are
retained in Git history.

## Results

- Final combined Python regression:116 passed,6 broker-dependent skips,118.62s.
  Secret-scanner regression added afterward:1 passed separately.
- Real Mosquitto/security regression:7 passed, no skips,19.59s. Three isolated
  interruptions recovered in640/594/625 ms; a prior Docker port-release failure
  remains documented rather than discarded.
- Production-only coverage:75.14%statements,56.69%branches. Instrumented test
  files are separated from the denominator; no production code is excluded.
- Frontend units:17 passed. Research/visual/security/Axe/keyboard browsers:18 passed.
  Auth browsers:6 passed. Workspace/real explanation/investigation browsers:4 passed.
- Genuine MQTT-to-browser trial: 24 unique sequence samples; p50 131.80 ms,
  p95 262.20 ms, p99 302.40 ms, 0.974 rendered sequences/s. Backend accepted 441
  sensor messages. One desktop benchmark passed; mobile is intentionally skipped.
  Single-machine clocks; observed rendering rate is not maximum broker throughput.
- Ruff/formatting, ESLint, TypeScript and production build passed. All six
  milestone7 push CI jobs passed (run50337027629). Final-head push and PR CI
  results are recorded in the draft PR and must be green before acceptance.
- npm and four Python runtime manifest audits report no known advisories after
  Pillow 13.0.0/Torch 2.13.0 upgrades. High-severity/high-confidence static gate
  passes; lower-severity/manual-triage findings remain explicit.
- Isolated backup1.414s; restore2.029s;33 table content fingerprints matched;
  corrupt-digest restore rejected. Single local samples are not production RTO.
- Equivalent verified-load/predict median20.269→13.468 ms; predictions and
  explanation values exactly equal. Local HTTP concurrency1/2/4/8achieved
  50.03/84.36/105.90/94.18 requests/s with zero errors.
- Frozen PatchCore score/field difference across runtime upgrade:0.0 for one
  train/good sample. This is compatibility evidence, not new held-out validation.

See the linked coverage, security, failure, backend/ML/frontend performance,
load, recovery and reliability reports. Raw evidence stays under ignored
data/phase9-security; scripts reproduce the experiments without user-data resets.

## Scientific and release limits

Historical research results remain unchanged: AI4I macroF1 .870913; metal_nut
image AUROC .9472, pixel AUROC .9073 and mask IoU .0226. These are previous-phase
results, not newly measured Phase 9 efficacy. No rubber seal validation or causal
physical diagnosis is claimed. Phase 8 independent enhanced-alert F1 .586207 was
below baseline .598291; that negative finding is preserved without threshold
retuning or benchmark partition reuse.

Formal Phase 10 readiness: conditional engineering handover only, not release or
production ready. Human accessibility, dependent-PR review and deployment
controls in PRODUCTION_READINESS_GAPS remain outstanding. The Phase 9 PR stays
draft. Do not merge, retarget previous PRs or begin Phase 10 without authorization.
