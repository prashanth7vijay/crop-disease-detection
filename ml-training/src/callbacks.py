import os
from typing import List

import tensorflow as tf

from src.config import cfg
from src.logging_config import get_logger

logger = get_logger(__name__)


def build_callbacks(phase_name: str) -> List[tf.keras.callbacks.Callback]:
    os.makedirs(cfg.CHECKPOINT_DIR, exist_ok=True)
    os.makedirs(cfg.LOGS_DIR, exist_ok=True)

    checkpoint_path = os.path.join(cfg.CHECKPOINT_DIR, f"best_model_{phase_name}.keras")
    tensorboard_dir = os.path.join(cfg.LOGS_DIR, "tensorboard", phase_name)
    csv_log_path = os.path.join(cfg.LOGS_DIR, f"training_log_{phase_name}.csv")

    callbacks = [
        tf.keras.callbacks.ModelCheckpoint(
            filepath=checkpoint_path,
            monitor="val_accuracy",
            mode="max",
            save_best_only=True,
            save_weights_only=False,
            verbose=1,
        ),
        tf.keras.callbacks.EarlyStopping(
            monitor="val_loss",
            patience=cfg.EARLY_STOPPING_PATIENCE,
            restore_best_weights=True,
            verbose=1,
        ),
        tf.keras.callbacks.ReduceLROnPlateau(
            monitor="val_loss",
            factor=cfg.REDUCE_LR_FACTOR,
            patience=cfg.REDUCE_LR_PATIENCE,
            min_lr=cfg.MIN_LEARNING_RATE,
            verbose=1,
        ),
        tf.keras.callbacks.TensorBoard(log_dir=tensorboard_dir, histogram_freq=1),
        tf.keras.callbacks.CSVLogger(csv_log_path, append=False),
    ]

    logger.info(
        "Built callbacks for phase '%s' — checkpoint: %s, tensorboard: %s, csv log: %s",
        phase_name,
        checkpoint_path,
        tensorboard_dir,
        csv_log_path,
    )
    return callbacks


def get_checkpoint_path(phase_name: str) -> str:
    return os.path.join(cfg.CHECKPOINT_DIR, f"best_model_{phase_name}.keras")