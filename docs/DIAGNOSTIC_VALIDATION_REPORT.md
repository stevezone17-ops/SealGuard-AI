# Independent synthetic evaluation

30 scenarios: 15 conditions x seeds8101/9209, distinct from development42. Rules and existing simulator were frozen at 52822cb before running. Source runner: backend/app/evaluation/independent.py. No model retraining or threshold tuning. Raw JSON is ignored data/phase8-acceptance/independent-evaluation.json.

Contiguous raw reference-band exceedance episodes; silence >=8s after fresh contact. Activation must occur within episode. No grace-window tuning. Quiet scenario/rule is one negative event opportunity. Transient misses remain FN. Sample state matching is separate.

|Engine|TP|FP|FN|TN opportunities|Precision|Recall|F1|Mean detection s|Mean recovery s|
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|phase5|35|0|47|122|1.0000|0.4268|0.5983|1.6571|0.0690|
|phase8_priority|35|0|47|122|1.0000|0.4268|0.5983|1.6571|0.0690|

Both versions have identical incident generation, as expected: priority changes do not improve detection. Event recall .4268 exposes misses including short pressure excursions/transients; do not hide these by redefining matching. Zero event FP is not zero sample FP (sample counts TP1003 FP2 FN130 TN12365). Duplicate rate0; missed-event rate.5732; no escalation in either original implementation. Quiet opportunity denominator is scenario/rule, not elapsed samples. No real industrial diagnostic accuracy or physical cause identification is established.

Diagnostic snapshots at45/75/89seconds record symptom lists, hypothesis counts, alternatives, missing/stale and unsupported states. These are descriptive evidence checks, not calibrated diagnoses. Unsupported operating conditions abstain; simulated leakage can remain within reference limits and is not guaranteed detected. Communication recovery is measured from observed silence episodes; missing values do not create measurement alerts.

![Measured F1](assets/phase8-acceptance/independent-alert-f1.png)

## Diagnostic evidence coverage

90snapshots (30scenarios x45/75/89seconds). State counts: {"conflicting": 10, "stale": 14, "sufficient": 60, "unsupported_operating_conditions": 6}. Hypotheses per snapshot equal observed abnormal symptoms; alternatives coverage 90/90. Missing/stale/unsupported and conflicting states are recorded explicitly. No incorrect physical-cause labels are generated because no physical-cause classification is claimed. Symptom agreement with observed reference-band exceedance is software correctness, not independent physical diagnosis accuracy. The simulator leakage scenario can remain within these bounds; fault-hypothesis sensitivity to latent causes is not guaranteed.

Failure-case note: the alternating missing-pressure simulator emits missing values on even ticks, while the frozen diagnostic snapshot schedule45/75/89uses odd ticks. Snapshot diagnostics therefore under-sample this intermittent absence; no claim of complete intermittent-missing sensitivity is made. Sample-level monitoring still receives every missing record, and unit tests verify explicit latest missing-value abstention. This cadence limitation is retained rather than changing evaluation timing after seeing results. Flow evaluation uses the existing pump-degradation scenario, which also affects vibration; it is not an isolated physical flow experiment.
