# Phase 8 implementation and verification

Historical eight-push delivery record follows. The final acceptance appendix below supersedes its outstanding-gap status; Phase 9 remains unapproved.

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

## Outstanding acceptance at the original delivery (superseded below)

Full Phase8 acceptance is NOT established. Remaining: independently evaluated combined/leakage/recovery simulator scenarios; event-level baseline/new-alert precision/recall/F1/detection/recovery delay comparison; new escalation/hysteresis/cooldown and investigation/resolution-note workflow; visual-only/model-only recommendation adapters; graphical global distribution/dependence plots beyond tables; hydraulic/class-specific explanation validation; broader role/concurrency/load tests and remaining benchmark categories. Existing tests are not substituted for missing comparative evaluation. Core integration is functional but is not production or physical-diagnosis validation.

Human accessibility under Phase7 remains pending (screen-reader speech, actual zoom/high contrast/native picker). Release/integration readiness is conditional on that review, PR8 dependency, final CI and scientific/functional gaps above. Both PRs stay draft/unmerged. Phase8 PR targets Phase7; retargeting requires explicit approval. Phase9 is not approved. No affiliation with Trelleborg is implied.


# Final acceptance: four additional milestones

Starting state: clean feature/phase8-explainable-ai-alerts at52822cbe3dc5588ae65d75f28cfe1dc7b846636e, matching remote. Original eight commits preserved. PR9 remains draft against feature/phase7-industrial-dashboard, dependent on draft PR8. No merge, retarget, new branch, reset, dataset/model retraining or Phase9 work.

|Additional milestone|Verified remote hash|Evidence|
|---|---|---|
|1 Independent evaluation|c9680ea351d5a9e5ba1ce4ad22f90fc5723ce489|30frozen simulator scenarios, matching-unit test, measured chart|
|2 Alert lifecycle|1f91205e763ba41986037ae0c66870b5b730ac39|6alert/PG tests, additive migration/drift check, independent enhanced rerun|
|3 Adapters and advanced explanations|11c272b384fbd537f33004ce7ccc4eea848e7255|3adapter/PG tests, real hydraulic class evaluation,80attribution perturbations, lint/types|
|4 Security/performance/final regression|Enclosing report commit; exact full SHA in PR9/delivery|Final checks and CI listed in PR metadata|

Every push was individually compared with ls-remote. The report cannot embed its own content-addressed commit hash; PR9 contains all four full hashes. Some early milestone lint findings and the fresh-database migration issue were corrected by the final verification changes rather than concealed.

## Resolved scientific evaluation gaps

Runner: backend/app/evaluation/independent.py. Frozen original Alerts source is checked into evaluation/frozen_alerts.py with a recorded SHA256, preserving Phase5 logic independently of later implementation. Development seed42; evaluation seeds8101/9209,15conditions each,90seconds/condition, noise.65or3, onset15/recovery65or persistent communication loss. Conditions cover normal, pressure, temperature, flow via pump-degradation, leakage, vibration, combined, communication loss/recovery, missing, stale, conflicting, noise, transient and unsupported settings. Simulator labels/configuration remain outside engine inputs. Evaluation was rerun unchanged after lifecycle implementation, without tuning to its outcomes.

Event matching is frozen: contiguous observed reference-band episodes, silence>=8seconds, activation within the episode; quiet scenario/rule is one negative opportunity. Sample matching is reported separately. Baseline/priority-only: TP35 FP0 FN47 TN122, precision1.0/recall.4268/F1.5983. Enhanced: TP34 FP0 FN48 TN122, precision1.0/recall.4146/F1.5862;20escalations. Enhanced mean detection1.6471s/recovery1.1786s versus baseline1.6571s/.0690s. No improvement is claimed. Hysteresis increases sample-level FP during confirmation, and short/transient episodes remain missed. Both event/sample confusion matrices, false-alarm/missed/duplicate rates, configurations, state/hypothesis/alternative coverage and negative results are in the evaluation reports. Raw JSON is ignored data/phase8-acceptance. Measured F1 chart is in docs/assets/phase8-acceptance.

Diagnostic snapshot cadence45/75/89uses odd ticks and under-samples the simulator's even-tick missing-pressure events; this evaluation limitation is explicitly retained, not hidden by changing evaluation times after results. Latest missing-value abstention is separately regression-tested. Flow condition also affects vibration under the original simulator, so it is not an isolated physical flow trial. Simulated symptom evaluation does not establish real fault-cause accuracy.

## Alert lifecycle and investigations

PostgreSQL mapped ingestion now uses EnhancedAlerts; research/default Alerts and the frozen baseline are unchanged. Three-observation activation, inward5%recovery band, confirmation counts, advancing fresh communication recovery and duplicate identity handling are explicit. Configurable SEALGUARD_IOT_ALERT_COOLDOWN_SECONDS (0-300,default10) groups unchanged repeated evidence without suppressing important incidents. Escalation uses magnitude, sustained10seconds, repeated observations and fresh supporting sensors; unknown asset criticality is not invented. No automatic priority de-escalation is claimed except informational resolved state. Audit entries record previous/new priority, rule version, reasons, measurements and timestamps; unique source keys make repeated flushes idempotent.

Operate permission supports investigation, validated eligible investigator assignment, required investigation/resolution notes, evidence references, timestamps and append-only activity. Manual resolution requires investigation; resolved records cannot reopen. Row locks serialize acknowledgement and transitions. A concurrent resolution test yields200/409 and no duplicate event; history survives application restart. Nullable additive schema preserves old records. Frontend exposes original evidence, state, activity, related asset/diagnostic histories, recommendations and order references. Current priority refreshes after resolution.

## Recommendation and explanation completeness

Fresh (<=1hour), commonly asset-associated model/visual/diagnostic sources may be reviewed independently or together. Model adapter accepts validated AI4I/valve/pump-leakage stored outputs with matching versioned explanation and original input contract. Missing/stale/incompatible evidence abstains. Visual adapter uses stored score, frozen threshold and localization provenance; no missing image or defect category is invented. Combined recommendations retain separate source snapshots, conflicts, missing information, alternatives and limitations; no fabricated failure probability is synthesized. Original diagnostic-only records are not overwritten. Scoped source keys deduplicate generation; configure-role acceptance and locked transactional work-order creation remain required.

Actual global values now support beeswarm-style signed distributions, mean-absolute bars, feature-value dependence scatter and individual waterfall, with tables/text alternatives. AI4I is binary class1; unsupported class requests return explicit unsupported state. Hydraulic valve73/80/90/100 uses exact tree-path class-probability differences (NOT SHAP), with weighted training root distribution as reference. Hydraulic pump-leakage0/1/2 uses native multiclass TreeSHAP raw margins. Each class's dimensions, frozen preprocessing/order, repeatability and additivity were verified on8validation observations. Cooler remains withheld because100was absent in training; accumulator remains withheld for poor frozen performance; LOF lacks this class-attribution adapter. No retraining occurred.

Expanded AI4I stability:16validation observations x5bounded feature perturbations=80comparisons; maximum attribution change1.74113, margin change1.80365, minimum absolute-attribution rank Spearman.66061, maximum additivity error1.90735e-6, class changes0. These results show local attribution sensitivity even without class changes, not general robustness. Exact perturbations/model digests/class durations are in EXPLANATION_EVALUATION.md. Source runner: ml/explainability/acceptance_evaluate.py.

## Security, concurrency and data preservation

Actual direct API matrix covers owner/admin/engineer/operator/viewer plus outsider. Readable scoped histories include predictions, inspections, global/local explanations, diagnostics, alerts/activity, recommendations, jobs and orders. Inspect mutations allow owner/admin/engineer; configure review/order actions deny operator/viewer; operate investigation allows operator and denies viewer. Notification contents/read state are recipient-scoped even for another engineer in the same workspace. Separate owned-workspace identifier substitutions are rejected, not merely hidden in UI. Authorized inspector job enqueue/cancel is verified without consuming existing user jobs.

Bounded concurrent tests cover cached and real uncached explanation requests, diagnostic generation, recommendation generation/review, order creation, notice read and acknowledgement/resolution. Source generation converges to one recommendation; approval returns200/409;8order retries converge to one order; duplicate acknowledgement stays one event. Four actual uncached explanation requests return the same persisted envelope, with one cache row. Diagnostic requests deliberately append separate timestamped snapshots rather than pretending they are idempotent. Escalation flushes use unique source keys, while ingestion remains a serialized single-worker path; multi-worker equipment monitoring is not certified.

Fresh-database rehearsal exposed an old dynamic migration importing today's recommendation metadata and creating source_key too early. The initial recommendation migration is now frozen/static. An isolated legacy-data upgrade to head plus Alembic check passed; existing application records were not reset. Test-created databases are the only disposable databases involved. Later safe downgrade refuses lossy removal of alternate-source recommendations.

## Actual performance and software verification

New performance categories are measured in XAI_PERFORMANCE_BENCHMARK.md: frozen AI4I inference/TreeSHAP, hydraulic class attribution, genuine PatchCore scoring and overlay mapping; scoped PostgreSQL query/commit; network-inclusive cached explanation/diagnostic/recommendation API; report-job execute duration; concurrency1/2/4 throughput/latency/errors; process CPU time/RSS; warmed browser global and chart action timing. Computation/SQL/ASGI/TCP/browser scopes are separated. Twenty-sample timings and24request loads do not claim p99; browser n1/n5 reports no percentile. CPU/RSS are measured process scopes, not continuous server peak. All use bounded synthetic records except timing on a genuine licensed training image, never held-out optimization.

Local full Python regression passed96tests before the final added real-concurrency/missing-observation regressions; those passed separately. Final full local run:97passed/5broker skips; the subsequently added latest-missing diagnostic regression also passed (2diagnostic tests). Final CI collects the complete source. Five Mosquitto tests passed in34.15seconds, separately from the five documented broker skips in combined pytest. Frontend17units passed. Desktop/mobile real-model, global-chart, recommendation and investigation workflows passed;14research browser checks passed. Additional final workspace/auth checks and CI results are recorded in PR metadata. Ruff/formatting, ESLint, TypeScript and production build are required final gates.

Initial parallel browser/lint runs exhausted local memory; a cold optional scientific-library import exceeded the existing15second proxy deadline under that load. The deadline was not disabled: the failure is retained as a deployment/cold-start limitation. Remaining checks were serialized, and warmed browser timing uses a separate fixture workspace. Hydration gating now prevents premature native form submission before handlers attach. Full-page screenshots in assets/phase8-acceptance were captured from actual synthetic-fixture workflows and visually inspected; no private data or licensed raw image is committed.

## Readiness and remaining limits

The four additional milestones resolve the requested implementation gaps within the supported research architecture. Unsupported model/classes, non-causal interpretation, synthetic scenario sensitivity, low frozen vision IoU, snapshot cadence, no actual physical diagnosis/safety assessment/RUL/savings, no paid notification delivery and local-only performance remain explicit scientific limits. No claim of production deployment or real industrial diagnostic accuracy is made. Compact SVG labels on mobile require the accessible tables or zoom; human usability is not inferred from Axe.

Phase8 software acceptance depends on final green CI and documented supported-scope tests. Overall integration/release readiness remains blocked by the postponed Phase7 human accessibility review and PR8 dependency. PR8/PR9 remain draft/unmerged; PR9 still targets Phase7. Phase9 may only be considered after those dependencies, owner review and explicit approval; it has not begun.

Final verification update: full local suite97passed/5broker skips; latest-missing regression separately2passed; real uncached attribution concurrency1passed; all-role/adapters/lifecycle targeted set4passed; actual Mosquitto5passed; frontend17units; research14browser checks; workspace2; warmed real-model/global/investigation2. Concurrent escalation persistence also passed with exactly one opened and one escalation event across four flushes. All raw final logs use acceptance-* under ignored data. Final auth and CI status are in PR9 metadata.

Final browser completion: authentication6passed separately from workspace2, avoiding combined-window rate-limit distortion. The intelligence UI now exposes class selection from stored model probability keys (AI4I restricted to its validated class1adapter) and labels output/reference spaces explicitly. New tiny hydraulic software fixtures exercise tree/multiclass output dimensions in CI without downloading or retraining frozen artifacts.

All existing browser specs were exercised in separate bounded runs: research14, auth6, workspace2, new intelligence2 (plus delivery refresh2), and actual MQTT-to-browser1desktop pass/1intentional mobile skip (synchronized desktop benchmark only). The five broker integration skips in combined Python were separately resolved by5actual Mosquitto passes. No unsupported scientific outputs were fabricated for CI; missing local artifacts are explicit skips while small labeled software fixtures cover hydraulic numerical adapters.
