# Phase 8 implementation and verification

Core workflows implemented; full scientific acceptance remains incomplete. Phase 9 is not ready or started.

## Starting state and dependency

Base: feature/phase7-industrial-dashboard at 7c12be1c5b88d001168d57fc3bbde89bbdc2bc12, matching remote with successful CI run 49874970562. Starting tree clean. Phase 8 explicitly authorized independently of postponed human accessibility review. PR #8 stays draft/unmerged. Baseline: 70 passed, 20 environment-dependent skips.

## Architecture

Scoped additive tables: explanations, diagnostics, recommendations, recommendation_events, notifications. Composite workspace foreign keys protect ownership; independent server grants protect retrieval/mutation; notices additionally restrict recipient. Unique method/source constraints and row-locked transactional order creation prevent duplicates. Historical predictions remain intact. New prediction inputs support regeneration; missing legacy inputs abstain. Models load from fixed paths with digest checks, never arbitrary executable inputs. Query/model batch limits bound work. Existing sessions, permissions, accounts/passwords, PostgreSQL volumes, SQLite data, models and datasets remain preserved. No retraining, destructive migration or held-out tuning occurred.

Frozen AI4I XGBoost TreeSHAP explains class 1 raw margin, with training tree-path cover reference, original/derived/one-hot feature metadata, baseline and signed contributions. It does not explain calibrated probability directly. Additivity uses atol1e-4/rtol1e-5. Global data: first 64 verified validation rows. Interface includes signed waterfall, contribution table, mean absolute importance and per-example dependence tables. Other model architectures abstain pending validation. Grad-CAM/integrated gradients are not claimed for incompatible targets. See XAI_RESEARCH_REVIEW.md and SHAP_IMPLEMENTATION.md.

Visual inference returns original-coordinate overlay with method/alignment/frozen-threshold provenance. History keeps compact metadata, not uploaded images/heatmap/mask/overlay artifacts. Patch distances and reconstruction errors are distinguished from attention. Existing MVTec metal_nut evaluation remains frozen: image AUROC .9472, AP .9884, F1 .8519; pixel AUROC .9073, AP .5749, mask IoU .0226; missed24/93, scoring median219.4ms. These are original Phase4 measurements, not remeasured Phase8. Low IoU prevents precise segmentation claims. CC BY-NC-SA4.0 applies; raw artifacts stay outside Git. Rubber-seal inspection is unvalidated.

Diagnostics use max1,000 observations over300seconds, exact timestamps, units, quality, freshness, mean/std/rate/trend, observed threshold span and exact-pair correlation. Missing/stale/limited/conflicting/sufficient/unsupported conditions are explicit. No interpolation or simulator labels enter inference. Window means are descriptive, not healthy baselines; gaps prevent continuous-duration inference. Recorded chart thresholds remain separate from frozen research alert limits.

Priorities augment existing incidents using explicit research-band deviation reasons: resolved informational, unknown low, communication loss medium, half-band deviation high, full-band critical. They are not certified safety risk; unknown asset criticality is not invented. Existing generation/deduplication/streak/acknowledgement/recovery remain authoritative.

Recommendation-v1 uses scoped diagnostic evidence with alternatives/missing observations. Missing/stale suggests data review; deviations suggest qualified sensor/operating-context/history review. Configure permission and an explicit recorded acceptance precede separate idempotent work-order creation. Defer/reject/notes/history persist. No physical action is automatic. In-app notifications are recipient/workspace scoped; no email/SMS/paid LLM is implemented.

## Measured verification

- 90 backend/data/ML/CV/PostgreSQL tests passed; five MQTT skips rerun separately: all5 passed against actual Mosquitto in7.59seconds.
- 16 frontend units passed; Ruff/formatting170files, ESLint, TypeScript and production build passed.
- 14 research browser checks passed, including vision, chart/navigation/keyboard/reduced-motion/Axe.
- 4 authenticated desktop/mobile workspace/intelligence workflows passed.
- 2 additional real-model desktop/mobile workflows generated stored AI4I predictions, displayed actual raw-margin explanations, reviewed recommendations and created orders.
- Two-account rejection, scoped cache/history, source deduplication, approval prerequisite, deferral, idempotent order and notification-recipient checks passed.
- Combined expanded auth suite hit unchanged rate limits after8passes; fresh-server scoped suites passed. Earlier misconfigured research tests inherited database mode and failed; rerun preserved research-mode configuration. These failures were not hidden by disabling tests.

Raw evidence: ignored data/phase8-regression-python.log, phase8-mqtt.log, phase8-unit.log, phase8-regression-browser.log, phase8-real-model.log, phase8-research.log. Earlier failed logs retained. Actual browser screenshot inspected during integration; source snapshots from earlier phases preserved.

|Measured operation|N|Median ms|p95 ms|p99 ms|
|---|---:|---:|---:|---:|
|Frozen TreeSHAP including preprocessing/packaging|10|9.5033|10.0550|Unavailable|
|Diagnostic120rows after5warmups|100|1.47075|3.1873|3.6324|
|Priority existing incident|100|.0014|.0017|.0056|

Max SHAP additivity error2.38419e-6; repeatability difference0; one +.01Nm torque probe changed no attribution. This small probe does not establish general robustness. Bounded service trial used .1875process CPU seconds/.1804wall seconds, sampled maximum RSS20,230,144bytes, not continuous peak or system utilization. Windows11build26300, Intel family6model151,12logical CPUs,RAM16,873,545,728bytes,Python3.12.3,Node22.23.2. API/DB/background-job/frontend-render/new CV timings unavailable rather than substituted from old results. See XAI_PERFORMANCE_BENCHMARK.md.

## Development pushes

|#|Commit|Scope|Remote verification|
|---|---|---|---|
|1|39ea102cbbce24f9e8bf9329041b34dc831e97c7|feat: establish explainable AI architecture and model explanation registry|Verified matching remote immediately after push|
|2|b0226660b386f4c95ee047be5e4f2412a7a2a7ef|feat: implement global and individual SHAP explanations for predictive maintenance|Verified matching remote immediately after push|
|3|7e69d129485d3cb2943101d3f9611536a64e37f3|feat: implement interpretable computer vision anomaly localization and inspection explanations|Verified matching remote immediately after push|
|4|d0cf3278a478ba01444eacf4180746e4c0c5e6b1|feat: implement evidence-based industrial fault diagnosis and sensor correlation|Verified matching remote immediately after push|
|5|1312abacf49066c4a992a3cd134ed2d3e40d0cd1|feat: implement explainable alert prioritization and industrial event intelligence|Verified matching remote immediately after push|
|6|2d7ad32b961126dc6cd7fbe86e45cd3920719896|feat: implement auditable maintenance recommendations and human approval workflows|Verified matching remote immediately after push|
|7|fac79147ec71cc32317c1af8bcf593c8575d7218|feat: integrate interactive explainable AI dashboard and maintenance notification center|Verified matching remote immediately after push|
|8|Enclosing commit; full SHA in PR/delivery|Regression/charts/unit correction/report|Verified after push in delivery metadata|

Earlier milestone6 had Ruff line-length findings corrected in later integration/final checks. Actual frontend browser inspection occurred after integration, not at each earlier backend-only push. This process limitation is recorded rather than inventing per-milestone browser results.

## Startup

From D:\SealGuard-AI run `.\scripts\start-dashboard-review.ps1`; existing authorized credentials are read privately from the existing running Docker database if the URL is absent. Existing schema must be migrated: from backend run `.venv/Scripts/python.exe -m alembic upgrade head` with the authorized process URL. Open http://127.0.0.1:3190/account/login and select Explainable intelligence in a workspace. Global development artifacts: from repository root run `backend/.venv/Scripts/python.exe -m ml.explainability.evaluate`. No model training is required.

## Outstanding acceptance and readiness

Full Phase8 acceptance is NOT established. Remaining: independently evaluated combined/leakage/recovery simulator scenarios; event-level baseline/new-alert precision/recall/F1/detection/recovery delay comparison; new escalation/hysteresis/cooldown and investigation/resolution-note workflow; visual-only/model-only recommendation adapters; graphical global distribution/dependence plots beyond tables; hydraulic/class-specific explanation validation; broader role/concurrency/load tests and remaining benchmark categories. Existing tests are not substituted for missing comparative evaluation. Core integration is functional but is not production or physical-diagnosis validation.

Human accessibility under Phase7 remains pending (screen-reader speech, actual zoom/high contrast/native picker). Release/integration readiness is conditional on that review, PR8 dependency, final CI and scientific/functional gaps above. Both PRs stay draft/unmerged. Phase8 PR targets Phase7; retargeting requires explicit approval. Phase9 is not approved. No affiliation with Trelleborg is implied.
