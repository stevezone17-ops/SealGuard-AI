from ml.evaluation.metrics import evaluate


def test_missing_class_remains_visible():
    report = evaluate([0, 0, 1], [0, 0, 0], classes=[0, 1])
    assert report["confusion_matrix"] == [[2, 0], [1, 0]]
    assert report["balanced_accuracy"] == 0.5
    assert report["class_report"]["1"] == {
        "precision": None,
        "recall": 0.0,
        "f1": 0.0,
        "support": 1,
    }
    assert report["roc_auc"] is None


def test_binary_ranking_uses_positive_class():
    report = evaluate([0, 1], [0, 1], classes=[0, 1], scores=[0.05, 0.9])
    assert report["roc_auc"] == report["average_precision"] == 1.0
