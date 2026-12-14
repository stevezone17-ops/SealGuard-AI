# Interpretation and limitations

Four models were frozen and evaluated on the official MVTec AD metal_nut
test split. The benchmark covers one component category and one acquisition
domain. PatchCore missed about one-quarter of official test anomalies at
the frozen image threshold and its mask IoU was 0.0226. The selected
autoencoder had zero mask overlap. The fixed-bin pixel ranking metrics
measure discrimination and can look strong even when the thresholded
regions remain too sparse.

Heatmaps identify model-sensitive regions. Scores are uncalibrated.
There is no original O-ring collection or independent seal validation.
The reported results therefore support comparative research on metal nuts.
Production inspection, physical defect boundaries, and safety decisions
require additional validation.
