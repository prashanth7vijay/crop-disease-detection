import io
import os

import numpy as np
import tensorflow as tf
from PIL import Image

from src.config import cfg
from src.preprocessing import apply_efficientnet_preprocessing, resize_and_convert, validate_image_file


def test_resize_and_convert_produces_correct_shape():
    fake_image = tf.random.uniform((300, 400, 3), maxval=255, dtype=tf.float32)
    fake_label = tf.constant(5)

    resized, label = resize_and_convert(fake_image, fake_label)

    assert resized.shape == (*cfg.IMAGE_SIZE, 3)
    assert label.numpy() == 5


def test_apply_efficientnet_preprocessing_changes_value_range():
    fake_image = tf.random.uniform((*cfg.IMAGE_SIZE, 3), minval=0, maxval=255, dtype=tf.float32)
    fake_label = tf.constant(0)

    preprocessed, _ = apply_efficientnet_preprocessing(fake_image, fake_label)

    assert preprocessed.shape == (*cfg.IMAGE_SIZE, 3)
    assert float(tf.reduce_max(preprocessed)) < 255.0 or float(tf.reduce_min(preprocessed)) < 0.0


def test_validate_image_file_accepts_real_image(tmp_path):
    image_path = tmp_path / "valid.jpg"
    Image.new("RGB", (50, 50), color="green").save(image_path)

    assert validate_image_file(str(image_path)) is True


def test_validate_image_file_rejects_corrupted_file(tmp_path):
    corrupted_path = tmp_path / "corrupted.jpg"
    corrupted_path.write_bytes(b"this is not a real image file")

    assert validate_image_file(str(corrupted_path)) is False


def test_validate_image_file_rejects_missing_file(tmp_path):
    missing_path = tmp_path / "does_not_exist.jpg"
    assert validate_image_file(str(missing_path)) is False