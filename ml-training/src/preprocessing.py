from typing import Tuple

import tensorflow as tf
from PIL import Image, UnidentifiedImageError

from src.config import cfg
from src.logging_config import get_logger

logger = get_logger(__name__)


def resize_and_convert(image: tf.Tensor, label: tf.Tensor) -> Tuple[tf.Tensor, tf.Tensor]:
    image = tf.image.resize(image, cfg.IMAGE_SIZE, method="area")
    image = tf.image.grayscale_to_rgb(image) if image.shape[-1] == 1 else image
    return image, label


def apply_efficientnet_preprocessing(image: tf.Tensor, label: tf.Tensor) -> Tuple[tf.Tensor, tf.Tensor]:
    image = tf.keras.applications.efficientnet.preprocess_input(image)
    return image, label


def validate_image_file(file_path: str) -> bool:
    try:
        with Image.open(file_path) as image:
            image.verify()
        return True
    except (UnidentifiedImageError, OSError, ValueError) as exc:
        logger.warning("Skipping invalid image file '%s': %s", file_path, exc)
        return False