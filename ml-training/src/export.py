import json
import os
import shutil
from datetime import datetime, timezone
from typing import Optional

import tensorflow as tf

from src.callbacks import get_checkpoint_path
from src.config import EXPECTED_CLASS_NAMES, MODEL_VERSION, cfg
from src.logging_config import get_logger
from src.trainer import PHASE2_NAME

logger = get_logger(__name__)

EXPORTED_MODEL_FILENAME = "best_model.keras"


def export_model(source_checkpoint_path: Optional[str] = None) -> str:
    source_checkpoint_path = source_checkpoint_path or get_checkpoint_path(PHASE2_NAME)
    if not os.path.isfile(source_checkpoint_path):
        raise FileNotFoundError(
            f"No checkpoint found at '{source_checkpoint_path}'. Run training "
            "(src/trainer.py) before exporting."
        )

    os.makedirs(cfg.FINAL_MODEL_DIR, exist_ok=True)
    destination_path = os.path.join(cfg.FINAL_MODEL_DIR, EXPORTED_MODEL_FILENAME)
    shutil.copy2(source_checkpoint_path, destination_path)

    model = tf.keras.models.load_model(destination_path)
    output_shape = model.output_shape

    if output_shape[-1] != cfg.NUM_CLASSES:
        raise ValueError(
            f"Exported model's output shape {output_shape} does not match "
            f"the expected {cfg.NUM_CLASSES} classes. Refusing to complete "
            f"export — this model would produce incorrect predictions if "
            f"deployed."
        )

    logger.info(
        "Model exported to '%s' and verified — output shape %s matches expected %d classes.",
        destination_path, output_shape, cfg.NUM_CLASSES,
    )
    return destination_path


def export_class_names() -> str:
    os.makedirs(cfg.FINAL_MODEL_DIR, exist_ok=True)
    output_path = os.path.join(cfg.FINAL_MODEL_DIR, "class_names.json")
    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(EXPECTED_CLASS_NAMES, f, indent=2)
    logger.info("class_names.json written to '%s' (%d classes).", output_path, len(EXPECTED_CLASS_NAMES))
    return output_path


def export_model_metadata(exported_model_path: str) -> str:
    
    evaluation_metrics_path = os.path.join(cfg.EVALUATION_DIR, "evaluation_metrics.json")
    test_metrics = None
    if os.path.isfile(evaluation_metrics_path):
        with open(evaluation_metrics_path, "r", encoding="utf-8") as f:
            test_metrics = json.load(f)
    else:
        logger.warning(
            "No evaluation_metrics.json found — model_metadata.json will "
            "omit test-set metrics. Run src/evaluator.py before exporting "
            "for complete metadata."
        )

    metadata = {
        "model_version": MODEL_VERSION,
        "exported_at": datetime.now(timezone.utc).isoformat(),
        "architecture": "EfficientNetB0 (transfer learning, ImageNet-pretrained)",
        "framework": "tensorflow",
        "tensorflow_version": tf.__version__,
        "input_shape": [*cfg.IMAGE_SIZE, cfg.CHANNELS],
        "preprocessing": "tf.keras.applications.efficientnet.preprocess_input",
        "num_classes": cfg.NUM_CLASSES,
        "model_file_size_bytes": os.path.getsize(exported_model_path),
        "training_config": {
            "phase1_epochs_configured": cfg.PHASE1_EPOCHS,
            "phase1_learning_rate": cfg.PHASE1_LEARNING_RATE,
            "phase2_epochs_configured": cfg.PHASE2_EPOCHS,
            "phase2_learning_rate": cfg.PHASE2_LEARNING_RATE,
            "fine_tune_unfreeze_layers": cfg.FINE_TUNE_UNFREEZE_LAYERS,
            "batch_size": cfg.BATCH_SIZE,
            "dropout_rate": cfg.DROPOUT_RATE,
            "label_smoothing": cfg.LABEL_SMOOTHING,
            "train_val_test_split": [cfg.TRAIN_SPLIT, cfg.VAL_SPLIT, cfg.TEST_SPLIT],
        },
        "test_set_metrics": test_metrics,
    }

    os.makedirs(cfg.FINAL_MODEL_DIR, exist_ok=True)
    output_path = os.path.join(cfg.FINAL_MODEL_DIR, "model_metadata.json")
    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(metadata, f, indent=2)
    logger.info("model_metadata.json written to '%s'.", output_path)
    return output_path


def export_training_history() -> Optional[str]:
    source_path = os.path.join(cfg.LOGS_DIR, "training_history.json")
    if not os.path.isfile(source_path):
        logger.warning("No training_history.json found at '%s' — skipping copy.", source_path)
        return None

    os.makedirs(cfg.FINAL_MODEL_DIR, exist_ok=True)
    destination_path = os.path.join(cfg.FINAL_MODEL_DIR, "training_history.json")
    shutil.copy2(source_path, destination_path)
    logger.info("training_history.json copied to '%s'.", destination_path)
    return destination_path


def run_export() -> str:
    logger.info("Starting export pipeline...")

    exported_model_path = export_model()
    export_class_names()
    export_model_metadata(exported_model_path)
    export_training_history()

    logger.info(
        "Export complete. Artifact bundle ready at '%s'.\n"
        "To deploy: copy '%s' to the backend's MODEL_PATH location "
        "(e.g. backend/ml/artifacts/crop_disease_efficientnetb0.keras) "
        "and set the backend's MODEL_PATH environment variable "
        "accordingly — no backend code changes are required.",
        cfg.FINAL_MODEL_DIR,
        exported_model_path,
    )
    return cfg.FINAL_MODEL_DIR


if __name__ == "__main__":
    run_export()