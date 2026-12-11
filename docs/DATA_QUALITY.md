# Dataset quality gates

Strict validation writes JSON diagnostics and exits with failure on structural
or integrity errors. Warning-only mode writes the same diagnostic status and
returns the report for inspection. Discontinuity and constant-channel checks
flag signals for review and keep original measurements. AI4I disagreement
between publisher labels is recorded as a warning. Raw files stay intact.

Hydraulic time coordinates are implicit sample indices on each channel's
native grid. The loader validates the documented grid and cycle alignment.
The visual index verifies mask correspondence. Identical bytes across the
official test boundary fail validation.

Run `python -m ml.validation.quality ai4i` after acquisition. Substitute
`hydraulic` or `mvtec` for the matching dataset.
