# Frozen localization evidence

Original metal_nut held-out results remain unchanged: image AUROC 0.9472, image AP 0.9884, image F1 0.8519, pixel AUROC 0.9073, pixel AP 0.5749, mask IoU 0.0226, 24/93 missed anomalies, median CPU scoring 219.4ms. See PHASE_4_COMPLETION.md for protocol. No new threshold tuning or test-mask optimization occurred. Low IoU reflects limited overlap of frozen-threshold anomaly maps with defect masks: useful ranking does not establish precise segmentation. No region-level accuracy is inferred from image-level metrics.
