from typing import Any

import tensorflow as tf

from src.config import cfg
from src.logging_config import get_logger

logger = get_logger(__name__)

BASE_MODEL_LAYER_NAME = "efficientnetb0"


def build_model() -> tf.keras.Model:
    inputs = tf.keras.Input(shape=(*cfg.IMAGE_SIZE, cfg.CHANNELS), name="image_input")

    base_model = tf.keras.applications.EfficientNetB0(
        include_top=False,
        weights="imagenet",
        input_shape=(*cfg.IMAGE_SIZE, cfg.CHANNELS),
        pooling=None,
    )
    base_model._name = BASE_MODEL_LAYER_NAME
    base_model.trainable = False  # Phase 1: frozen base, train only the head

    x = base_model(inputs, training=False)
    x = tf.keras.layers.GlobalAveragePooling2D(name="global_avg_pool")(x)
    x = tf.keras.layers.BatchNormalization(name="head_bn_1")(x)
    x = tf.keras.layers.Dropout(cfg.DROPOUT_RATE, name="head_dropout_1")(x)
    x = tf.keras.layers.Dense(256, activation="relu", name="head_dense")(x)
    x = tf.keras.layers.BatchNormalization(name="head_bn_2")(x)
    x = tf.keras.layers.Dropout(cfg.DROPOUT_RATE, name="head_dropout_2")(x)
    outputs = tf.keras.layers.Dense(cfg.NUM_CLASSES, activation="softmax", name="disease_output")(x)

    model = tf.keras.Model(inputs=inputs, outputs=outputs, name="crop_disease_efficientnetb0")

    trainable_params = sum(tf.size(w).numpy() for w in model.trainable_weights)
    total_params = model.count_params()
    logger.info(
        "Model built — %s total params, %s trainable (base frozen).",
        f"{total_params:,}",
        f"{trainable_params:,}",
    )

    return model


def compile_model(model: tf.keras.Model, learning_rate: float) -> None:
    model.compile(
        optimizer=tf.keras.optimizers.Adam(learning_rate=learning_rate),
        loss=tf.keras.losses.CategoricalCrossentropy(label_smoothing=cfg.LABEL_SMOOTHING),
        metrics=[
            "accuracy",
            tf.keras.metrics.Precision(name="precision"),
            tf.keras.metrics.Recall(name="recall"),
        ],
    )
    logger.info("Model compiled with learning_rate=%s", learning_rate)


def unfreeze_top_layers(model: tf.keras.Model, num_layers_to_unfreeze: int) -> None:

    base_model = model.get_layer(BASE_MODEL_LAYER_NAME)
    base_model.trainable = True

    freeze_until_index = len(base_model.layers) - num_layers_to_unfreeze
    for layer in base_model.layers[:freeze_until_index]:
        layer.trainable = False

    refrozen_bn_count = 0
    for layer in base_model.layers[freeze_until_index:]:
        if isinstance(layer, tf.keras.layers.BatchNormalization):
            layer.trainable = False
            refrozen_bn_count += 1

    trainable_params = sum(tf.size(w).numpy() for w in model.trainable_weights)
    logger.info(
        "Unfroze top %d layers of base model (%d BatchNorm layers re-frozen). "
        "Trainable params now: %s",
        num_layers_to_unfreeze,
        refrozen_bn_count,
        f"{trainable_params:,}",
    )


def load_model_for_inference(model_path: str) -> tf.keras.Model:
    model = tf.keras.models.load_model(model_path)
    logger.info("Loaded model from '%s' for inference/evaluation.", model_path)
    return model