import tensorflow as tf

from src.config import cfg

def build_augmentation_pipeline() -> tf.keras.Sequential:
    return tf.keras.Sequential(
        [
            tf.keras.layers.RandomFlip("horizontal"),
            tf.keras.layers.RandomRotation(0.08),
            tf.keras.layers.RandomZoom(0.15),
            tf.keras.layers.RandomContrast(0.15),
            tf.keras.layers.RandomBrightness(0.15, value_range=(0, 255)),
            tf.keras.layers.RandomTranslation(0.1, 0.1),
        ],
        name="augmentation_pipeline",
    )


def apply_augmentation(image: tf.Tensor, label: tf.Tensor, augmentation_pipeline: tf.keras.Sequential):
    image = augmentation_pipeline(image, training=True)
    return image, label