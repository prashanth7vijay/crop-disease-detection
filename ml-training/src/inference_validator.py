import json
import os
import time
from typing import Dict, List

import numpy as np
import tensorflow as tf

from src.config import EXPECTED_CLASS_NAMES, cfg
from src.logging_config import get_logger

logger = get_logger(__name__)


class InferenceContractError(Exception):
    """Raised when the exported model fails to satisfy the backend's inference contract."""


def _mirror_backend_preprocess(image_array: np.ndarray) -> np.ndarray:
    import cv2
    from tensorflow.keras.applications.efficientnet import preprocess_input

    resized = cv2.resize(image_array, cfg.IMAGE_SIZE, interpolation=cv2.INTER_AREA)
    normalized = preprocess_input(resized.astype(np.float32))
    return np.expand_dims(normalized, axis=0)


def _mirror_backend_decode_top_k(probabilities: np.ndarray, class_names: List[str], k: int = 3) -> List[Dict]:
    k = min(k, len(probabilities))
    top_indices = np.argsort(probabilities)[::-1][:k]
    return [
        {"label": class_names[i], "confidence": round(float(probabilities[i]), 4)}
        for i in top_indices
    ]


def validate_model_loads_without_custom_objects(model_path: str) -> tf.keras.Model:
    try:
        model = tf.keras.models.load_model(model_path)
    except Exception as exc:  # noqa: BLE001
        raise InferenceContractError(
            f"Model at '{model_path}' failed to load via a bare "
            f"tf.keras.models.load_model() call (no custom_objects) — this "
            f"is exactly how the backend loads it, so this model is NOT "
            f"deployable as-is. Original error: {exc}"
        ) from exc

    logger.info("✓ Model loads without custom_objects (matches backend's load_model() call).")
    return model


def validate_input_output_shapes(model: tf.keras.Model) -> None:
    expected_input_shape = (None, *cfg.IMAGE_SIZE, cfg.CHANNELS)
    expected_output_shape = (None, cfg.NUM_CLASSES)

    if tuple(model.input_shape) != expected_input_shape:
        raise InferenceContractError(
            f"Model input shape {model.input_shape} does not match expected "
            f"{expected_input_shape}."
        )
    if tuple(model.output_shape) != expected_output_shape:
        raise InferenceContractError(
            f"Model output shape {model.output_shape} does not match expected "
            f"{expected_output_shape}."
        )

    logger.info(
        "✓ Input/output shapes match contract: input %s, output %s.",
        model.input_shape, model.output_shape,
    )


def validate_class_names_file(class_names_path: str) -> List[str]:
    if not os.path.isfile(class_names_path):
        raise InferenceContractError(f"class_names.json not found at '{class_names_path}'.")

    with open(class_names_path, "r", encoding="utf-8") as f:
        class_names = json.load(f)

    if class_names != EXPECTED_CLASS_NAMES:
        raise InferenceContractError(
            "class_names.json does NOT match the backend's expected class "
            "order (config.EXPECTED_CLASS_NAMES). Deploying this file would "
            "cause the backend to report the wrong disease name for a given "
            "model output index."
        )

    logger.info("✓ class_names.json matches backend's expected class order (%d classes).", len(class_names))
    return class_names


def validate_end_to_end_prediction(model: tf.keras.Model, class_names: List[str]) -> None:
    rng = np.random.default_rng(seed=42)
    synthetic_image = rng.integers(0, 256, size=(300, 300, 3), dtype=np.uint8)

    start_time = time.time()
    preprocessed = _mirror_backend_preprocess(synthetic_image)

    if preprocessed.shape != (1, *cfg.IMAGE_SIZE, cfg.CHANNELS):
        raise InferenceContractError(
            f"Preprocessed shape {preprocessed.shape} does not match expected "
            f"(1, {cfg.IMAGE_SIZE[0]}, {cfg.IMAGE_SIZE[1]}, {cfg.CHANNELS})."
        )

    raw_output = model.predict(preprocessed, verbose=0)
    probabilities = raw_output[0]
    processing_time_ms = round((time.time() - start_time) * 1000, 2)

    if probabilities.shape != (cfg.NUM_CLASSES,):
        raise InferenceContractError(
            f"Model output shape {probabilities.shape} does not match expected ({cfg.NUM_CLASSES},)."
        )
    if not np.isclose(probabilities.sum(), 1.0, atol=1e-3):
        raise InferenceContractError(
            f"Output probabilities sum to {probabilities.sum():.6f}, expected ~1.0 "
            f"(is the final layer really a softmax?)."
        )
    if not np.all((probabilities >= 0) & (probabilities <= 1)):
        raise InferenceContractError("Output contains probability values outside [0, 1].")

    top_predictions = _mirror_backend_decode_top_k(probabilities, class_names, k=3)
    if len(top_predictions) != 3:
        raise InferenceContractError(f"Expected 3 top predictions, got {len(top_predictions)}.")
    for prediction in top_predictions:
        if prediction["label"] not in class_names:
            raise InferenceContractError(f"Decoded label '{prediction['label']}' not in class_names.")

    logger.info(
        "OK End-to-end prediction succeeded in %.2fms. Top prediction: '%s' (%.2f%% confidence).",
        processing_time_ms, top_predictions[0]["label"], top_predictions[0]["confidence"] * 100,
    )


def run_full_validation(final_model_dir: str = None) -> bool:
    final_model_dir = final_model_dir or cfg.FINAL_MODEL_DIR
    model_path = os.path.join(final_model_dir, "best_model.keras")
    class_names_path = os.path.join(final_model_dir, "class_names.json")

    logger.info("=== Running backend inference contract validation ===")
    logger.info("Artifact directory: %s", final_model_dir)

    model = validate_model_loads_without_custom_objects(model_path)
    validate_input_output_shapes(model)
    class_names = validate_class_names_file(class_names_path)
    validate_end_to_end_prediction(model, class_names)

    logger.info("=== ALL CHECKS PASSED — model is compatible with the deployed backend ===")
    return True


if __name__ == "__main__":
    run_full_validation()