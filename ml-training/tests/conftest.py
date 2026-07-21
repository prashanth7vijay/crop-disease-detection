import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import pytest
import tensorflow as tf

tf.get_logger().setLevel("ERROR")


@pytest.fixture()
def offline_efficientnet(monkeypatch):

    original = tf.keras.applications.EfficientNetB0

    def patched(*args, **kwargs):
        kwargs["weights"] = None
        return original(*args, **kwargs)

    monkeypatch.setattr(tf.keras.applications, "EfficientNetB0", patched)
    yield


@pytest.fixture()
def temp_artifact_dirs(tmp_path, monkeypatch):
    
    from src.config import cfg

    monkeypatch.setattr(cfg, "CHECKPOINT_DIR", str(tmp_path / "checkpoints"))
    monkeypatch.setattr(cfg, "FINAL_MODEL_DIR", str(tmp_path / "final_model"))
    monkeypatch.setattr(cfg, "LOGS_DIR", str(tmp_path / "logs"))
    monkeypatch.setattr(cfg, "EVALUATION_DIR", str(tmp_path / "evaluation"))
    yield tmp_path