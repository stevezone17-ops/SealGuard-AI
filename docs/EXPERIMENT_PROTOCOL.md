# Experiment protocol

A configuration names the dataset, target and estimator family, random
seed, parameters and feature contract. The run identifier hashes this
configuration together with the source and split hashes, preprocessing
description, metrics and software environment. Reports are written
atomically under `data/reports/experiments`. A rerun with the same
configuration replaces its report.

Record training and validation outcomes during development. Freeze model
configuration, preprocessing, calibration and thresholds before accessing
held-out outcomes. Treat the two UCI benchmarks independently. The
hydraulic stability flag describes experimental conditions.
