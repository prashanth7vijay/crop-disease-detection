from typing import Tuple

import cv2
import numpy as np
from PIL import Image

from utils.logger import get_logger

logger = get_logger(__name__)
print("LOADED PREPROCESS FILE:", __file__)

def preprocess_image(image: Image.Image, target_size: int = 160) -> np.ndarray:
    
    from tensorflow.keras.applications.efficientnet import preprocess_input

    image_array = np.array(image, dtype=np.uint8)  # shape: (H, W, 3), RGB

    resized = cv2.resize(
        image_array, (target_size, target_size), interpolation=cv2.INTER_AREA
    )
    normalized = preprocess_input(resized.astype(np.float32))

    batched = np.expand_dims(normalized, axis=0)  # shape: (1, H, W, 3)
    return batched
    print("TARGET SIZE =", target_size)


def get_output_shape_summary(target_size: int = 160) -> Tuple[int, int, int, int]:
    return (1, target_size, target_size, 3)