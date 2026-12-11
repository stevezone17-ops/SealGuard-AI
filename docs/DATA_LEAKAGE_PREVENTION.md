# Dataset splits and leakage prevention

Hydraulic cycles and AI4I rows use a 60/20/20 contiguous partition in
publisher order. The same first 60% supplies development EDA. Complete
cycles stay together. Runs, time gaps and a reliable asset grouping key
are unavailable. The experimental order clusters controlled settings and
the chronological split can omit target classes from training. Review
per-split distributions before choosing a benchmark. AI4I tool wear and
temperature evolve sequentially, so this policy prioritizes contiguous
holdouts over random stratification.

MVTec test data stays in the official test partition. A deterministic
content-grouped sample of training normals supplies validation. Use that
holdout to estimate normal false positives. Evaluate localization and
defect detection with official test masks after settings are frozen.

For future O-ring data, map specimen IDs with the grouped assignment
function and check unique photograph identifiers and exact content hashes
using the audit function. Near duplicates and lot/capture effects still
need review before release.

AI4I fits transforms after splitting, with training-only imputation,
scaling and encoding. Hydraulic feature computation uses each cycle
independently. Image augmentation is training-only. Split manifests record
source and assignment hashes, placement, class counts and grouping.
