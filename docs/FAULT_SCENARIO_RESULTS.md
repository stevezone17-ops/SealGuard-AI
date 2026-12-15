# Fault scenario results

Combined faults produced alerts on all 10 evaluated asset incidents.
No normal comparison asset alerted. Communication loss produced no
measurement alerts on its 10 incidents because samples ceased. Across
these cases, event-level precision was 1.00, recall 0.50, F1 0.667,
false-positive rate 0.00 and false-negative rate 0.50. These are synthetic
scenario results for the stated event matching rule. Silence is surfaced
through stale/offline twin state. Browser latency, broker reconnection time
and peak memory were not measured in this benchmark.

The reliability follow-up supersedes the original silence results above.
The dedicated watchdog detected all 10 held-out communication-loss
incidents. See the updated matching protocol and measured results.
[Resource and alert evaluation](IOT_RESOURCE_EVALUATION.md)
