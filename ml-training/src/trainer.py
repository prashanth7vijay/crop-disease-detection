import json
import os
from typing import Dict, Optional, Tuple

import tensorflow as tf

from src.callbacks import build_callbacks, get_checkpoint_path
from src.config import MODEL_VERSION, cfg
from src.dataset import build_pipelines
from src.logging_config import get_logger
from src.model import build_model, compile_model, load_model_for_inference, unfreeze_top_layers

logger = get_logger(__name__)

PHASE1_NAME = "phase1_feature_extraction"
PHASE2_NAME = "phase2_fine_tuning"


def configure_hardware() -> bool:
    gpus = tf.config.list_physical_devices("GPU")

    if not gpus:
        logger.warning(
            "No GPU detected — training will run on CPU. This will be "
            "significantly slower; expect hours rather than minutes per "
            "epoch on the full PlantVillage dataset."
        )
        return False

    for gpu in gpus:
        try:
            tf.config.experimental.set_memory_growth(gpu, True)
        except RuntimeError as exc:
            logger.warning("Could not set memory growth for %s: %s", gpu, exc)

    logger.info("Detected %d GPU(s): %s", len(gpus), [gpu.name for gpu in gpus])

    if cfg.USE_MIXED_PRECISION:
        tf.keras.mixed_precision.set_global_policy("mixed_float16")
        logger.info("Mixed precision (mixed_float16) enabled.")
    else:
        logger.info("Mixed precision disabled by config — using float32.")

    return True


def train_phase1(
    train_ds: tf.data.Dataset, val_ds: tf.data.Dataset, resume: bool = True
) -> Tuple[tf.keras.Model, Optional[Dict]]:
    checkpoint_path = get_checkpoint_path(PHASE1_NAME)

    if resume and os.path.isfile(checkpoint_path):
        logger.info("Phase 1 checkpoint already exists at '%s' — resuming (skipping training).", checkpoint_path)
        model = load_model_for_inference(checkpoint_path)
        return model, None

    logger.info("=== Phase 1: Feature Extraction (frozen base) ===")
    model = build_model()
    compile_model(model, cfg.PHASE1_LEARNING_RATE)

    history = model.fit(
        train_ds,
        validation_data=val_ds,
        epochs=cfg.PHASE1_EPOCHS,
        callbacks=build_callbacks(PHASE1_NAME),
    )

    logger.info("Phase 1 complete. Best checkpoint saved to '%s'.", checkpoint_path)
    return model, history.history


def train_phase2(
    train_ds: tf.data.Dataset, val_ds: tf.data.Dataset, resume: bool = True
) -> Tuple[tf.keras.Model, Optional[Dict]]:
    phase2_checkpoint_path = get_checkpoint_path(PHASE2_NAME)

    if resume and os.path.isfile(phase2_checkpoint_path):
        logger.info("Phase 2 checkpoint already exists at '%s' — resuming (skipping training).", phase2_checkpoint_path)
        model = load_model_for_inference(phase2_checkpoint_path)
        return model, None

    phase1_checkpoint_path = get_checkpoint_path(PHASE1_NAME)
    if not os.path.isfile(phase1_checkpoint_path):
        raise FileNotFoundError(
            f"Phase 1 checkpoint not found at '{phase1_checkpoint_path}'. "
            "Phase 2 requires Phase 1 to have completed first — run "
            "train_phase1() before train_phase2()."
        )

    logger.info("=== Phase 2: Fine-Tuning (top %d base layers unfrozen) ===", cfg.FINE_TUNE_UNFREEZE_LAYERS)
    model = load_model_for_inference(phase1_checkpoint_path)
    unfreeze_top_layers(model, cfg.FINE_TUNE_UNFREEZE_LAYERS)
    compile_model(model, cfg.PHASE2_LEARNING_RATE)

    history = model.fit(
        train_ds,
        validation_data=val_ds,
        epochs=cfg.PHASE2_EPOCHS,
        callbacks=build_callbacks(PHASE2_NAME),
    )

    logger.info("Phase 2 complete. Best checkpoint saved to '%s'.", phase2_checkpoint_path)
    return model, history.history


def save_training_history(phase1_history: Optional[Dict], phase2_history: Optional[Dict]) -> str:
    combined = {
        "phase1_feature_extraction": phase1_history or {},
        "phase2_fine_tuning": phase2_history or {},
    }

    os.makedirs(cfg.LOGS_DIR, exist_ok=True)
    output_path = os.path.join(cfg.LOGS_DIR, "training_history.json")
    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(combined, f, indent=2)

    logger.info("Training history saved to '%s'.", output_path)
    return output_path


def run_training_pipeline() -> tf.keras.Model:
    logger.info("Starting training pipeline — model version: %s", MODEL_VERSION)

    configure_hardware()
    train_ds, val_ds, _test_ds, class_names = build_pipelines()
    logger.info("Loaded %d classes.", len(class_names))

    _phase1_model, phase1_history = train_phase1(train_ds, val_ds)
    phase2_model, phase2_history = train_phase2(train_ds, val_ds)

    save_training_history(phase1_history, phase2_history)

    logger.info("Training pipeline complete.")
    return phase2_model


if __name__ == "__main__":
    run_training_pipeline()