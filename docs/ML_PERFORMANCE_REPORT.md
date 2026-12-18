# Frozen model performance

Equivalent uncached/cached load + predict trials used the same frozen AI4I bytes,
validation row, process, hardware and package versions, 20 samples after one warmup.
Digest: ec5c03cda0000c89fe1ebda8681135cb92d5d5e47a83e28249a9124d42107914.

| Trial | Median ms | p95 ms |
| --- | --- | --- |
| Uncached deserialization + predict | 20.269 | 20.705 |
| Verified-byte cache + predict | 13.468 | 14.489 |

Median reduction: 33.55% for this workload. Predictions match exactly (rtol=0,
atol=0); explanation records/global values match exactly. The cache holds at most
four read-only models and checks actual file bytes/digest on every request. It
cannot return a cached artifact after the source becomes corrupt or missing.
Sampled RSS: 277,512,192 vs 277,581,824 bytes; not continuous peak measurements.

Separate warm computation trials, 20 samples plus warmup, median/p95 milliseconds:
AI4I prediction 12.354/12.944; TreeSHAP 19.699/21.986; valve path explanation
13.394/15.284; pump leakage attribution 12.448/12.987; PatchCore scoring
59.404/72.045; visual explanation mapping 42.937/43.932.
These use the existing Torch 2.8.0 runtime; any security upgrade requires another
equivalence check. No model was retrained or tuned on official test partitions.
