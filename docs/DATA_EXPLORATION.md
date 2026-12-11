# Exploratory analysis

Run `python -m ml.analysis.explore ai4i` and substitute `hydraulic` or
`mvtec` as needed. Results are written to the local reports directory.
Hydraulic and AI4I plots use the first 60% of publisher rows. Later
chronological blocks remain outside analytical plots. Visual analysis
uses official test labels only to report inventory, and development uses
the publisher training images. No visual examples are exported.

The hydraulic script reports native sampling rates, example waveforms,
cycle means, missing measurements, correlations and conditional statistics.
AI4I reports distributions, temperature and load relationships, label
imbalance and label-mode discrepancies. Treat strong associations as
descriptive. Generator rules and repeated rig configurations can produce
associations that do not transfer to external equipment.

## Observed AI4I development results

The first 6,000 rows contain 255 failures (4.25%) and 19 aggregate/mode
disagreements. Air and process temperature correlate at 0.930, and torque
and rotational speed at −0.875. These are consistent with the documented
generator relationships. Preserve both the class imbalance and the
unmodified aggregate outcome when evaluating the pipeline.

## Observed hydraulic development results

The first 1,323 cycles had no missing signals and included 491 potentially
unstable cycles. This block only contains cooler conditions 3 and 20.
Chronological partitions can exclude some operating conditions from
training, which limits supervised benchmark interpretation.
