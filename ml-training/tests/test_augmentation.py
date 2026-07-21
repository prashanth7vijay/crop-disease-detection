import tensorflow as tf

from src.augmentation import apply_augmentation, build_augmentation_pipeline
from src.config import cfg


def test_augmentation_pipeline_preserves_shape():
    pipeline = build_augmentation_pipeline()
    fake_image = tf.random.uniform((*cfg.IMAGE_SIZE, 3), maxval=255)
    fake_label = tf.constant(1)

    augmented_image, label = apply_augmentation(fake_image, fake_label, pipeline)

    assert augmented_image.shape == (*cfg.IMAGE_SIZE, 3)
    assert label.numpy() == 1


def test_augmentation_pipeline_is_stochastic():

    pipeline = build_augmentation_pipeline()
    fake_image = tf.random.uniform((*cfg.IMAGE_SIZE, 3), maxval=255, seed=1)
    fake_label = tf.constant(0)

    result_a, _ = apply_augmentation(fake_image, fake_label, pipeline)
    result_b, _ = apply_augmentation(fake_image, fake_label, pipeline)

    assert not tf.reduce_all(tf.equal(result_a, result_b))


def test_augmentation_output_values_stay_in_valid_pixel_range():
    pipeline = build_augmentation_pipeline()
    fake_image = tf.random.uniform((*cfg.IMAGE_SIZE, 3), minval=0, maxval=255)
    fake_label = tf.constant(0)

    augmented_image, _ = apply_augmentation(fake_image, fake_label, pipeline)

    assert not tf.reduce_any(tf.math.is_nan(augmented_image))
    assert float(tf.reduce_min(augmented_image)) > -50
    assert float(tf.reduce_max(augmented_image)) < 305