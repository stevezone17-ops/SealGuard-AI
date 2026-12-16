# Anomaly visualization guide

Use shared zoom, native panning, opacity and visibility controls to review the original, genuine heatmap and binary mask. Original-coordinate alignment and frozen thresholds remain unchanged. The numeric inferno legend is generated from the same palette as the heatmap and labels the actual clipped anomaly-score normalization. It is not a calibrated defect-probability scale.

The API reports display bounds, actual data range, frozen pixel threshold and normalization. No bounding box or defect type is invented by the UI. Low mask IoU remains a localization limitation. See TELEMETRY_ANOMALY_REFINEMENT_VERIFICATION.md and PHASE_7_COMPLETION.md.
