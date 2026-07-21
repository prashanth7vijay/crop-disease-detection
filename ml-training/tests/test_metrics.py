import json
import os

import numpy as np

from src.metrics import (
    compute_classification_metrics,
    plot_confusion_matrix,
    plot_training_curves,
    save_classification_report_text,
)


def test_compute_classification_metrics_perfect_predictions():
    class_names = ["a", "b", "c"]
    y_true = np.array([0, 1, 2, 0, 1, 2])
    y_pred = y_true.copy()

    result = compute_classification_metrics(y_true, y_pred, class_names)

    assert result["accuracy"] == 1.0
    assert result["macro_f1"] == 1.0


def test_compute_classification_metrics_detects_errors():
    class_names = ["a", "b", "c"]
    y_true = np.array([0, 0, 0, 1, 1, 1, 2, 2, 2])
    y_pred = np.array([0, 0, 1, 1, 1, 1, 2, 2, 0])  # 2 errors out of 9

    result = compute_classification_metrics(y_true, y_pred, class_names)

    assert 0.7 < result["accuracy"] < 0.8
    assert result["macro_f1"] < 1.0
    assert "per_class_report" in result


def test_save_classification_report_text_writes_file(tmp_path):
    class_names = ["a", "b"]
    y_true = np.array([0, 1, 0, 1])
    y_pred = np.array([0, 1, 1, 1])
    output_path = str(tmp_path / "report.txt")

    save_classification_report_text(y_true, y_pred, class_names, output_path)

    assert os.path.isfile(output_path)
    content = open(output_path).read()
    assert "a" in content and "b" in content


def test_plot_confusion_matrix_writes_image(tmp_path):
    class_names = [f"class_{i}" for i in range(5)]
    rng = np.random.default_rng(0)
    y_true = rng.integers(0, 5, size=50)
    y_pred = rng.integers(0, 5, size=50)
    output_path = str(tmp_path / "cm.png")

    plot_confusion_matrix(y_true, y_pred, class_names, output_path)

    assert os.path.isfile(output_path)
    assert os.path.getsize(output_path) > 0


def test_plot_training_curves_writes_both_plots(tmp_path):
    history = {
        "phase1_feature_extraction": {
            "accuracy": [0.5, 0.6], "val_accuracy": [0.4, 0.5],
            "loss": [1.2, 1.0], "val_loss": [1.3, 1.1],
        },
        "phase2_fine_tuning": {
            "accuracy": [0.7], "val_accuracy": [0.65],
            "loss": [0.8], "val_loss": [0.9],
        },
    }
    history_path = tmp_path / "training_history.json"
    history_path.write_text(json.dumps(history))
    output_dir = str(tmp_path / "plots")

    plot_training_curves(str(history_path), output_dir)

    assert os.path.isfile(os.path.join(output_dir, "accuracy_curve.png"))
    assert os.path.isfile(os.path.join(output_dir, "loss_curve.png"))