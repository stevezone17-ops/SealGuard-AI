# Estimated anomaly regions

Resize spatial scores to the network canvas, remove the letterbox margins and interpolate to source dimensions. Use the frozen native-coordinate smoothing parameter (zero by default). Label four-connected regions above the numeric cutoff and report their pixel areas and bounding boxes. Pixel AUROC, AP, micro IoU and Dice use native-resolution ground truth. AUPRO is unavailable. An estimated anomaly boundary does not establish a physical defect.
