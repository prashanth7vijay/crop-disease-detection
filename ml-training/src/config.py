import os
from dataclasses import dataclass, field
from typing import List, Tuple

EXPECTED_CLASS_NAMES: List[str] = [
    "Apple___Apple_scab",
    "Apple___Black_rot",
    "Apple___Cedar_apple_rust",
    "Apple___healthy",
    "Blueberry___healthy",
    "Cherry_(including_sour)___Powdery_mildew",
    "Cherry_(including_sour)___healthy",
    "Corn_(maize)___Cercospora_leaf_spot Gray_leaf_spot",
    "Corn_(maize)___Common_rust_",
    "Corn_(maize)___Northern_Leaf_Blight",
    "Corn_(maize)___healthy",
    "Grape___Black_rot",
    "Grape___Esca_(Black_Measles)",
    "Grape___Leaf_blight_(Isariopsis_Leaf_Spot)",
    "Grape___healthy",
    "Orange___Haunglongbing_(Citrus_greening)",
    "Peach___Bacterial_spot",
    "Peach___healthy",
    "Pepper,_bell___Bacterial_spot",
    "Pepper,_bell___healthy",
    "Potato___Early_blight",
    "Potato___Late_blight",
    "Potato___healthy",
    "Raspberry___healthy",
    "Soybean___healthy",
    "Squash___Powdery_mildew",
    "Strawberry___Leaf_scorch",
    "Strawberry___healthy",
    "Tomato___Bacterial_spot",
    "Tomato___Early_blight",
    "Tomato___Late_blight",
    "Tomato___Leaf_Mold",
    "Tomato___Septoria_leaf_spot",
    "Tomato___Spider_mites Two-spotted_spider_mite",
    "Tomato___Target_Spot",
    "Tomato___Tomato_Yellow_Leaf_Curl_Virus",
    "Tomato___Tomato_mosaic_virus",
    "Tomato___healthy",
]

NUM_CLASSES: int = len(EXPECTED_CLASS_NAMES)

MODEL_VERSION: str = "efficientnetb0-plantvillage-v1.0.0"


@dataclass(frozen=True)
class Config:
    """Immutable configuration object — import `cfg` from this module, don't instantiate your own."""


    PROJECT_ROOT: str = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    RAW_DATA_DIR: str = field(default_factory=lambda: os.path.join(
        os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data", "raw"
    ))
    DATASET_SUBDIR: str = "color"
    CHECKPOINT_DIR: str = field(default_factory=lambda: os.path.join(
        os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "artifacts", "checkpoints"
    ))
    FINAL_MODEL_DIR: str = field(default_factory=lambda: os.path.join(
        os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "artifacts", "final_model"
    ))
    LOGS_DIR: str = field(default_factory=lambda: os.path.join(
        os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "artifacts", "training_logs"
    ))
    EVALUATION_DIR: str = field(default_factory=lambda: os.path.join(
        os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "artifacts", "evaluation"
    ))

    IMAGE_SIZE: Tuple[int, int] = (160, 160)  # EfficientNetB0's native input size
    CHANNELS: int = 3
    NUM_CLASSES: int = NUM_CLASSES

    TRAIN_SPLIT: float = 0.80
    VAL_SPLIT: float = 0.10
    TEST_SPLIT: float = 0.10
    RANDOM_SEED: int = 42  # fixed seed -> reproducible splits across runs

    BATCH_SIZE: int = 2
    PHASE1_EPOCHS: int = 2
    PHASE1_LEARNING_RATE: float = 1e-3

    PHASE2_EPOCHS: int = 1
    PHASE2_LEARNING_RATE: float = 1e-5
    FINE_TUNE_UNFREEZE_LAYERS: int = 30  # unfreeze the top N layers of the base model

    DROPOUT_RATE: float = 0.3
    LABEL_SMOOTHING: float = 0.1

    EARLY_STOPPING_PATIENCE: int = 5
    REDUCE_LR_PATIENCE: int = 3
    REDUCE_LR_FACTOR: float = 0.5
    MIN_LEARNING_RATE: float = 1e-7

    USE_MIXED_PRECISION: bool = False  # auto-disabled if no compatible GPU is detected
    SHUFFLE_BUFFER_SIZE: int = 1000

cfg = Config()