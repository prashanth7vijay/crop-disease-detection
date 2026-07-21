import os

import numpy as np
import pytest
import tensorflow as tf

from src.config import cfg
from src.model import BASE_MODEL_LAYER_NAME, build_model, compile_model, load_model_for_inference, unfreeze_top_layers


def test_build_model_produces_correct_output_shape(offline_efficientnet):
    model = build_model()
    assert model.input_shape == (None, *cfg.IMAGE_SIZE, cfg.CHANNELS)
    assert model.output_shape == (None, cfg.NUM_CLASSES)


def test_base_model_is_frozen_initially(offline_efficientnet):
    model = build_model()
    base_model = model.get_layer(BASE_MODEL_LAYER_NAME)
    assert base_model.trainable is False


def test_get_layer_finds_base_model_by_name(offline_efficientnet):
    model = build_model()
    base_model = model.get_layer(BASE_MODEL_LAYER_NAME)
    assert base_model is not None
    assert len(base_model.layers) > 50  # EfficientNetB0 has ~230 internal layers


def test_compile_model_sets_up_optimizer_and_loss(offline_efficientnet):
    model = build_model()
    compile_model(model, learning_rate=0.001)
    assert model.optimizer is not None
    assert isinstance(model.loss, tf.keras.losses.CategoricalCrossentropy)


def test_forward_pass_output_is_valid_probability_distribution(offline_efficientnet):
    model = build_model()
    compile_model(model, learning_rate=0.001)

    dummy_input = np.random.uniform(-1, 1, size=(2, *cfg.IMAGE_SIZE, cfg.CHANNELS)).astype("float32")
    output = model.predict(dummy_input, verbose=0)

    assert output.shape == (2, cfg.NUM_CLASSES)
    assert np.allclose(output.sum(axis=1), 1.0, atol=1e-4)
    assert np.all((output >= 0) & (output <= 1))


def test_unfreeze_top_layers_increases_trainable_params(offline_efficientnet):
    model = build_model()
    compile_model(model, cfg.PHASE1_LEARNING_RATE)
    frozen_trainable_count = sum(w.shape.num_elements() for w in model.trainable_weights)

    unfreeze_top_layers(model, cfg.FINE_TUNE_UNFREEZE_LAYERS)
    compile_model(model, cfg.PHASE2_LEARNING_RATE)
    unfrozen_trainable_count = sum(w.shape.num_elements() for w in model.trainable_weights)

    assert unfrozen_trainable_count > frozen_trainable_count


def test_unfreeze_top_layers_keeps_batchnorm_frozen(offline_efficientnet):
    """BatchNorm layers must stay frozen even within the unfrozen layer range — see model.py's docstring for why."""
    model = build_model()
    base_model = model.get_layer(BASE_MODEL_LAYER_NAME)
    unfreeze_top_layers(model, cfg.FINE_TUNE_UNFREEZE_LAYERS)

    freeze_until_index = len(base_model.layers) - cfg.FINE_TUNE_UNFREEZE_LAYERS
    unfrozen_range_layers = base_model.layers[freeze_until_index:]
    batchnorm_layers_in_range = [l for l in unfrozen_range_layers if isinstance(l, tf.keras.layers.BatchNormalization)]

    assert len(batchnorm_layers_in_range) > 0, "test setup issue: expected at least one BN layer in the unfrozen range"
    assert all(layer.trainable is False for layer in batchnorm_layers_in_range)


def test_save_and_reload_round_trip(offline_efficientnet, tmp_path):
    model = build_model()
    compile_model(model, cfg.PHASE1_LEARNING_RATE)

    save_path = str(tmp_path / "test_model.keras")
    model.save(save_path)
    assert os.path.isfile(save_path)

    reloaded = load_model_for_inference(save_path)
    dummy_input = np.random.uniform(-1, 1, size=(1, *cfg.IMAGE_SIZE, cfg.CHANNELS)).astype("float32")
    output = reloaded.predict(dummy_input, verbose=0)
    assert output.shape == (1, cfg.NUM_CLASSES)