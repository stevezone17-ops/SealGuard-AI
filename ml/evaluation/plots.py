"""Render figures from already recorded held-out metrics."""

import matplotlib
from ml.inference.registry import directory, inventory

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402


def run():
    output = directory() / "evaluation"
    output.mkdir(parents=True, exist_ok=True)
    for name, model in inventory().items():
        if "test" not in model:
            continue
        result = model["test"]
        figure, axes = plt.subplots(2, 2, figsize=(9, 7))
        axes[0, 0].imshow(result["confusion_matrix"], cmap="Blues")
        for i, row in enumerate(result["confusion_matrix"]):
            for j, value in enumerate(row):
                axes[0, 0].text(j, i, str(value), ha="center", va="center")
        classes = result["classes"]
        axes[0, 0].set(
            xticks=range(len(classes)),
            yticks=range(len(classes)),
            xticklabels=classes,
            yticklabels=classes,
            xlabel="Predicted",
            ylabel="Observed",
        )
        for key, axis, labels in (
            ("precision_recall", axes[0, 1], ("Recall", "Precision")),
            ("roc", axes[1, 0], ("False-positive rate", "True-positive rate")),
            ("calibration", axes[1, 1], ("Predicted probability", "Observed fraction")),
        ):
            if key not in result:
                axis.set_axis_off()
                continue
            if key == "precision_recall":
                precision, recall = result[key]
                axis.plot(recall, precision)
            elif key == "calibration":
                axis.plot(result[key]["predicted"], result[key]["observed"], marker="o")
                axis.plot([0, 1], [0, 1], linestyle="--")
            else:
                axis.plot(*result[key])
            axis.set(xlabel=labels[0], ylabel=labels[1])
        figure.suptitle(name)
        figure.tight_layout()
        figure.savefig(output / f"{name}.png")
        plt.close(figure)


if __name__ == "__main__":
    run()
