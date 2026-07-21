import json
import os
from typing import Tuple

import numpy as np
import tensorflow as tf

from src.callbacks import get_checkpoint_path
from src.config import cfg
from src.dataset import build_eval_pipeline, load_raw_datasets
from src.logging_config import get_logger
from src.metrics import (
    compute_classification_metrics,
    plot_confusion_matrix,
    plot_training_curves,
    save_classification_report_text,
)
from src.model import load_model_for_inference
from src.trainer import PHASE2_NAME

logger = get_logger(__name__)


def collect_predictions(model: tf.keras.Model, test_ds: tf.data.Dataset) -> Tuple[np.ndarray, np.ndarray]:
    y_true_batches = []
    y_pred_batches = []

    for images, one_hot_labels in test_ds:
        predictions = model.predict(images, verbose=0)
        y_pred_batches.append(np.argmax(predictions, axis=1))
        y_true_batches.append(np.argmax(one_hot_labels.numpy(), axis=1))

    y_true = np.concatenate(y_true_batches)
    y_pred = np.concatenate(y_pred_batches)

    logger.info("Collected predictions for %d test samples.", len(y_true))
    return y_true, y_pred


def run_evaluation(model_path: str = None) -> dict:
    model_path = model_path or get_checkpoint_path(PHASE2_NAME)
    if not os.path.isfile(model_path):
        raise FileNotFoundError(
            f"No model found at '{model_path}'. Run training (src/trainer.py) "
            "before running evaluation."
        )

    os.makedirs(cfg.EVALUATION_DIR, exist_ok=True)

    logger.info("Loading model from '%s' for evaluation...", model_path)
    model = load_model_for_inference(model_path)

    logger.info("Loading test set (held out, never seen during training)...")
    _train_ds, _val_ds, test_ds_raw, class_names = load_raw_datasets()
    test_ds = build_eval_pipeline(test_ds_raw)

    y_true, y_pred = collect_predictions(model, test_ds)

    metrics_summary = compute_classification_metrics(y_true, y_pred, class_names)

    per_class_report = metrics_summary.pop("per_class_report")
    with open(os.path.join(cfg.EVALUATION_DIR, "per_class_report.json"), "w", encoding="utf-8") as f:
        json.dump(per_class_report, f, indent=2)

    with open(os.path.join(cfg.EVALUATION_DIR, "evaluation_metrics.json"), "w", encoding="utf-8") as f:
        json.dump(metrics_summary, f, indent=2)

    save_classification_report_text(
        y_true, y_pred, class_names, os.path.join(cfg.EVALUATION_DIR, "classification_report.txt")
    )
    plot_confusion_matrix(
        y_true, y_pred, class_names, os.path.join(cfg.EVALUATION_DIR, "confusion_matrix.png")
    )

    training_history_path = os.path.join(cfg.LOGS_DIR, "training_history.json")
    if os.path.isfile(training_history_path):
        plot_training_curves(training_history_path, cfg.EVALUATION_DIR)
    else:
        logger.warning(
            "No training_history.json found at '%s' — skipping training curve "
            "plots (run src/trainer.py first to generate it).",
            training_history_path,
        )

    logger.info(
        "Evaluation complete. Final test accuracy: %.4f, macro F1: %.4f. "
        "Artifacts saved to '%s'.",
        metrics_summary["accuracy"],
        metrics_summary["macro_f1"],
        cfg.EVALUATION_DIR,
    )

    return metrics_summary


if __name__ == "__main__":
    run_evaluation()