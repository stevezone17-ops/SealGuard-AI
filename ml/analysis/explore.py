"""Generate reproducible development-only figures and summary reports."""

import argparse
from collections import Counter
from pathlib import Path

import matplotlib
import numpy as np
import pandas as pd
from ml.datasets import ai4i, hydraulic, visual
from ml.datasets.registry import data_root, write_json

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402


def development_count(count: int) -> int:
    return count * 3 // 5


def save(figure: plt.Figure, directory: Path, name: str) -> None:
    figure.tight_layout()
    figure.savefig(directory / f"{name}.png", dpi=145)
    plt.close(figure)


def correlations(frame: pd.DataFrame, directory: Path) -> None:
    corr = frame.corr()
    corr.to_csv(directory / "correlations.csv")
    figure, axis = plt.subplots(figsize=(10, 8))
    chart = axis.imshow(corr, vmin=-1, vmax=1, cmap="coolwarm")
    axis.set_xticks(range(len(corr)), corr.columns, rotation=90)
    axis.set_yticks(range(len(corr)), corr.index)
    figure.colorbar(chart, ax=axis)
    save(figure, directory, "correlations")


def hydraulic_eda(source: Path, directory: Path) -> dict:
    all_labels = hydraulic.load_labels(source)
    count = development_count(len(all_labels))
    labels = all_labels.iloc[:count]
    means = {}
    figure, axes = plt.subplots(6, 3, figsize=(13, 12))
    hist, hist_axes = plt.subplots(6, 3, figsize=(13, 12))
    missing = {}
    for axis, histogram, name in zip(axes.flat, hist_axes.flat, hydraulic.CHANNELS):
        values = hydraulic.load_channel(source, name, len(all_labels))
        hz, unit = hydraulic.CHANNELS[name]
        development = values[:count]
        means[name] = development.mean(axis=1)
        missing[name] = int(np.isnan(development).sum())
        axis.plot(np.arange(values.shape[1]) / hz, development[0])
        axis.set_title(f"{name} ({unit}, {hz} Hz)")
        histogram.hist(means[name], bins=30)
        histogram.set_title(f"{name} cycle means")
        del development, values
    save(figure, directory, "cycle_signals")
    save(hist, directory, "distributions")
    frame = pd.DataFrame(means, index=labels.index)
    correlations(frame, directory)
    frame.describe().to_csv(directory / "cycle_statistics.csv")
    for condition in labels:
        frame.groupby(labels[condition]).mean().to_csv(directory / f"by_{condition}.csv")
    return {
        "development_cycles": count,
        "missing": missing,
        "labels": {name: dict(column.value_counts().items()) for name, column in labels.items()},
    }


def ai4i_eda(source: Path, directory: Path) -> dict:
    frame = ai4i.load(source).sort_index()
    frame = frame.iloc[: development_count(len(frame))]
    plot = frame[ai4i.NUMERIC].hist(figsize=(12, 8), bins=30).flat[0].figure
    save(plot, directory, "distributions")
    figure, axes = plt.subplots(1, 2, figsize=(11, 4))
    for axis, (x, y) in zip(axes, [ai4i.NUMERIC[:2], ai4i.NUMERIC[2:4]], strict=True):
        axis.scatter(frame[x], frame[y], s=3, alpha=0.25)
        axis.set(xlabel=x, ylabel=y)
    save(figure, directory, "relationships")
    correlations(frame[ai4i.NUMERIC], directory)
    counts = frame[[ai4i.TARGET, *ai4i.MODES]].sum()
    figure = counts.plot.bar(rot=45, ylabel="Positive rows").figure
    save(figure, directory, "failures")
    return {
        "development_rows": len(frame),
        "positive": {key: int(v) for key, v in counts.items()},
        "failure_rate": float(frame[ai4i.TARGET].mean()),
        "mode_disagreement": int((frame[ai4i.MODES].any(axis=1) != frame[ai4i.TARGET]).sum()),
    }


def visual_eda(source: Path, directory: Path) -> dict:
    samples = visual.load(source)
    counts = Counter(f"{item.category}/{item.split}/{item.defect}" for item in samples)
    figure = pd.Series(counts).plot.bar(rot=35, ylabel="Images").figure
    save(figure, directory, "counts")
    return {
        "split_counts": dict(counts),
        "masks": sum(item.mask is not None for item in samples),
        "training_dimensions": dict(
            Counter(
                f"{item.dimensions[0]}x{item.dimensions[1]}"
                for item in samples
                if item.split == "train"
            )
        ),
    }


def run(identifier: str) -> dict:
    root = data_root()
    directory = root / "reports" / "eda" / identifier
    directory.mkdir(parents=True, exist_ok=True)
    explore = {"ai4i": ai4i_eda, "hydraulic": hydraulic_eda, "mvtec": visual_eda}[identifier]
    report = explore(root / "raw" / identifier, directory)
    write_json(directory / "summary.json", report)
    return report


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("dataset", choices=["hydraulic", "ai4i", "mvtec"])
    print(run(parser.parse_args().dataset))
