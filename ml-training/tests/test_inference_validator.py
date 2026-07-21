import json
import os

import pytest
import tensorflow as tf

from src.config import EXPECTED_CLASS_NAMES, cfg
from src.inference_validator import InferenceContractError, run_full_validation
from src.model import build_model, compile_model


def _write_valid_bundle(directory, offline_efficientnet):
    os.makedirs(directory, exist_ok=True)
    model = build_model()
    compile_model(model, cfg.PHASE1_LEARNING_RATE)
    model.save(os.path.join(directory, "best_model.keras"))
    with open(os.path.join(directory, "class_names.json"), "w") as f:
        json.dump(EXPECTED_CLASS_NAMES, f)


def test_validation_passes_for_a_compliant_bundle(offline_efficientnet, tmp_path):
    bundle_dir = str(tmp_path / "final_model")
    _write_valid_bundle(bundle_dir, offline_efficientnet)

    assert run_full_validation(bundle_dir) is True


def test_validation_fails_for_scrambled_class_order(offline_efficientnet, tmp_path):
    bundle_dir = str(tmp_path / "final_model")
    _write_valid_bundle(bundle_dir, offline_efficientnet)

    scrambled = EXPECTED_CLASS_NAMES.copy()
    scrambled[0], scrambled[1] = scrambled[1], scrambled[0]
    with open(os.path.join(bundle_dir, "class_names.json"), "w") as f:
        json.dump(scrambled, f)

    with pytest.raises(InferenceContractError, match="class order"):
        run_full_validation(bundle_dir)


def test_validation_fails_for_wrong_output_shape(tmp_path):
    bundle_dir = str(tmp_path / "final_model")
    os.makedirs(bundle_dir, exist_ok=True)

    inputs = tf.keras.Input(shape=(224, 224, 3))
    x = tf.keras.layers.GlobalAveragePooling2D()(tf.keras.layers.Conv2D(4, 3)(inputs))
    outputs = tf.keras.layers.Dense(10, activation="softmax")(x)  # wrong: 10, not 38
    wrong_model = tf.keras.Model(inputs, outputs)
    wrong_model.save(os.path.join(bundle_dir, "best_model.keras"))
    with open(os.path.join(bundle_dir, "class_names.json"), "w") as f:
        json.dump(EXPECTED_CLASS_NAMES, f)

    with pytest.raises(InferenceContractError, match="output shape"):
        run_full_validation(bundle_dir)


def test_validation_fails_for_missing_class_names_file(offline_efficientnet, tmp_path):
    bundle_dir = str(tmp_path / "final_model")
    os.makedirs(bundle_dir, exist_ok=True)
    model = build_model()
    compile_model(model, cfg.PHASE1_LEARNING_RATE)
    model.save(os.path.join(bundle_dir, "best_model.keras"))
    # class_names.json deliberately not written

    with pytest.raises(InferenceContractError, match="class_names.json not found"):
        run_full_validation(bundle_dir)


def test_validation_fails_for_missing_model_file(tmp_path):
    bundle_dir = str(tmp_path / "final_model")
    os.makedirs(bundle_dir, exist_ok=True)
    with open(os.path.join(bundle_dir, "class_names.json"), "w") as f:
        json.dump(EXPECTED_CLASS_NAMES, f)

    with pytest.raises(InferenceContractError):
        run_full_validation(bundle_dir)