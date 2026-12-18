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

## Enhanced lifecycle independent rerun

Same frozen30scenarios, seeds and matching definitions; no tuning after results.

|Engine|TP|FP|FN|Event F1|Mean detection s|Mean recovery s|Escalations|
|---|---:|---:|---:|---:|---:|---:|---:|
|phase5|35|0|47|0.5983|1.6571|0.0690|0|
|phase8_priority|35|0|47|0.5983|1.6571|0.0690|0|
|enhanced|34|0|48|0.5862|1.6471|1.1786|20|

Enhanced hysteresis reduces event recall to.4146 and increases mean recovery delay to1.1786s. Sample FP29 versus2 baseline reflects intentional recovery confirmation, not improved diagnostic accuracy. Transient and intermittent excursions remain a limitation. No detection improvement is claimed.

## Sample-level results (separate denominator)

|Engine|TP|FP|FN|TN|Precision|Recall|F1|
|---|---:|---:|---:|---:|---:|---:|---:|
|phase5|1003|2|130|12365|0.9980|0.8853|0.9383|
|phase8_priority|1003|2|130|12365|0.9980|0.8853|0.9383|
|enhanced|1005|29|128|12338|0.9720|0.8870|0.9275|
