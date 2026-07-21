import json
import os
from typing import Dict, List

import matplotlib

matplotlib.use("Agg")  # non-interactive backend — this pipeline runs headless (CLI/CI), never in a GUI session
import matplotlib.pyplot as plt
import numpy as np
import seaborn as sns
from sklearn.metrics import (
    classification_report,
    confusion_matrix,
    f1_score,
    precision_score,
    recall_score,
)

from src.logging_config import get_logger

logger = get_logger(__name__)


def compute_classification_metrics(
    y_true: np.ndarray, y_pred: np.ndarray, class_names: List[str]
) -> Dict:
    accuracy = float(np.mean(y_true == y_pred))
    macro_precision = float(precision_score(y_true, y_pred, average="macro", zero_division=0))
    macro_recall = float(recall_score(y_true, y_pred, average="macro", zero_division=0))
    macro_f1 = float(f1_score(y_true, y_pred, average="macro", zero_division=0))
    weighted_f1 = float(f1_score(y_true, y_pred, average="weighted", zero_division=0))

    report_dict = classification_report(
        y_true, y_pred, target_names=class_names, output_dict=True, zero_division=0
    )

    logger.info(
        "Evaluation — accuracy: %.4f, macro precision: %.4f, macro recall: %.4f, macro F1: %.4f",
        accuracy, macro_precision, macro_recall, macro_f1,
    )

    return {
        "accuracy": accuracy,
        "macro_precision": macro_precision,
        "macro_recall": macro_recall,
        "macro_f1": macro_f1,
        "weighted_f1": weighted_f1,
        "per_class_report": report_dict,
    }


def save_classification_report_text(y_true: np.ndarray, y_pred: np.ndarray, class_names: List[str], output_path: str) -> None:
    report_text = classification_report(y_true, y_pred, target_names=class_names, zero_division=0)
    with open(output_path, "w", encoding="utf-8") as f:
        f.write(report_text)
    logger.info("Classification report saved to '%s'.", output_path)


def plot_confusion_matrix(
    y_true: np.ndarray, y_pred: np.ndarray, class_names: List[str], output_path: str
) -> None:
    
    matrix = confusion_matrix(y_true, y_pred, labels=range(len(class_names)))
    row_sums = matrix.sum(axis=1, keepdims=True)
    normalized_matrix = np.divide(matrix, row_sums, where=row_sums != 0)

    plt.figure(figsize=(16, 14))
    sns.heatmap(
        normalized_matrix,
        annot=False,
        cmap="Blues",
        xticklabels=class_names,
        yticklabels=class_names,
        vmin=0,
        vmax=1,
    )
    plt.title("Confusion Matrix (row-normalized)")
    plt.xlabel("Predicted")
    plt.ylabel("Actual")
    plt.xticks(rotation=90, fontsize=6)
    plt.yticks(rotation=0, fontsize=6)
    plt.tight_layout()
    plt.savefig(output_path, dpi=150)
    plt.close()

    logger.info("Confusion matrix plot saved to '%s'.", output_path)


def plot_training_curves(training_history_path: str, output_dir: str) -> None:
    
    with open(training_history_path, "r", encoding="utf-8") as f:
        history = json.load(f)

    os.makedirs(output_dir, exist_ok=True)

    phase1 = history.get("phase1_feature_extraction", {})
    phase2 = history.get("phase2_fine_tuning", {})

    for metric_name, title in [("accuracy", "Accuracy"), ("loss", "Loss")]:
        train_values = (phase1.get(metric_name, []) or []) + (phase2.get(metric_name, []) or [])
        val_values = (phase1.get(f"val_{metric_name}", []) or []) + (phase2.get(f"val_{metric_name}", []) or [])

        if not train_values:
            logger.warning("No '%s' data found in training history — skipping plot.", metric_name)
            continue

        plt.figure(figsize=(10, 6))
        epochs = range(1, len(train_values) + 1)
        plt.plot(epochs, train_values, label=f"Train {title}", marker="o", markersize=3)
        if val_values:
            plt.plot(epochs, val_values, label=f"Validation {title}", marker="o", markersize=3)

        phase1_epoch_count = len(phase1.get(metric_name, []) or [])
        if phase1_epoch_count and phase1_epoch_count < len(train_values):
            plt.axvline(x=phase1_epoch_count + 0.5, color="gray", linestyle="--", label="Fine-tuning starts")

        plt.title(f"Training vs. Validation {title}")
        plt.xlabel("Epoch")
        plt.ylabel(title)
        plt.legend()
        plt.grid(alpha=0.3)
        plt.tight_layout()

        output_path = os.path.join(output_dir, f"{metric_name}_curve.png")
        plt.savefig(output_path, dpi=150)
        plt.close()
        logger.info("%s curve plot saved to '%s'.", title, output_path)