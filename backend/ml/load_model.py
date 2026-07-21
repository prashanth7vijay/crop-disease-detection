import os
from typing import Any, Optional

from ml.labels import NUM_CLASSES
from utils.logger import get_logger

logger = get_logger(__name__)

# Module-level singleton, populated on first call to get_model().
_model: Optional[Any] = None
_model_path_loaded_from: Optional[str] = None
_is_placeholder_model: bool = False


def load_model(model_path: str, input_size: int = 224) -> Any:
    global _model, _model_path_loaded_from, _is_placeholder_model

    if _model is not None:
        logger.debug("Model already loaded in this process — reusing existing instance")
        return _model

    
    import tensorflow as tf

    if os.path.isfile(model_path):
        try:
            _model = tf.keras.models.load_model(model_path)
            _model_path_loaded_from = model_path
            _is_placeholder_model = False
            logger.info("Loaded trained model from '%s'", model_path)
            return _model
        except Exception:
            import traceback

            traceback.print_exc()

            logger.exception(
                "Failed to load model from '%s' — falling back to placeholder model",
                model_path,
            )

    logger.warning(
        "No valid trained model found at '%s'. Using a PLACEHOLDER model. "
        "Predictions will NOT be meaningful until the real trained model "
        "is placed at this path.",
        model_path,
    )
    _model = _build_placeholder_model(input_size)
    _model_path_loaded_from = None
    _is_placeholder_model = True
    return _model


def _build_placeholder_model(input_size: int) -> Any:
    
    import tensorflow as tf

    inputs = tf.keras.Input(shape=(input_size, input_size, 3), name="image_input")
    x = tf.keras.layers.GlobalAveragePooling2D()(inputs)
    outputs = tf.keras.layers.Dense(
        NUM_CLASSES, activation="softmax", name="disease_output"
    )(x)
    model = tf.keras.Model(inputs=inputs, outputs=outputs, name="placeholder_classifier")
    return model


def get_model() -> Any:
    
    if _model is None:
        raise RuntimeError(
            "Model requested before it was loaded. Ensure load_model() "
            "is called during application startup."
        )
    return _model


def is_placeholder_model() -> bool:
    
    return _is_placeholder_model


def get_loaded_model_path() -> Optional[str]:
    
    return _model_path_loaded_from