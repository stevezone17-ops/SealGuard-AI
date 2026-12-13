"""Describe the training coverage of publisher-defined hydraulic conditions."""

from collections.abc import Iterable

from ml.datasets.hydraulic import LABELS


def target_coverage(target: str, learned: Iterable[int]) -> dict:
    if target == "unstable" or target not in LABELS:
        raise ValueError("Expected a hydraulic component target")
    supported = sorted({int(label) for label in learned})
    documented = LABELS[target]
    if set(supported) - documented:
        raise ValueError("Learned class is outside the publisher target domain")
    missing = sorted(documented - set(supported))
    return {
        "supported_classes": supported,
        "documented_classes": sorted(documented),
        "missing_training_classes": missing,
        "coverage": "partial" if missing else "complete",
    }
