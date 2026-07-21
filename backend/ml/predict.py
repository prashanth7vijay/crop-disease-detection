import time
from typing import Any, Dict

import numpy as np
from PIL import Image

from ml.labels import decode_top_k
from ml.load_model import get_model, is_placeholder_model
from ml.preprocess import preprocess_image
from middleware.exceptions import InferenceError
from utils.logger import get_logger

logger = get_logger(__name__)


def predict(image: Image.Image, input_size: int = 160, top_k: int = 3) -> Dict[str, Any]:
    
    start_time = time.time()

    try:
        model = get_model()
        preprocessed = preprocess_image(image, target_size=input_size)


        raw_output = model.predict(preprocessed, verbose=0)
        probabilities: np.ndarray = raw_output[0]  # unwrap the batch dimension

        top_results = decode_top_k(probabilities, k=top_k)
        best = top_results[0]

        processing_time_ms = round((time.time() - start_time) * 1000, 2)

        result = {
            "disease_name": best["label"],
            "crop_type": best["crop_type"],
            "confidence": best["confidence"],
            "top_predictions": top_results,
            "processing_time_ms": processing_time_ms,
            "is_placeholder_model": is_placeholder_model(),
        }

        logger.info(
            "Inference completed",
            extra={
                "disease_name": result["disease_name"],
                "confidence": result["confidence"],
                "processing_time_ms": processing_time_ms,
                "placeholder_model": result["is_placeholder_model"],
            },
        )

        return result

    except Exception as exc:  # noqa: BLE001 - any inference-time failure is an InferenceError
        logger.error("Inference failed: %s", str(exc), exc_info=True)
        raise InferenceError(
            "The model failed to process this image. Please try again "
            "with a different image."
        ) from exc


def initialize_model(model_path: str, input_size: int = 160) -> None:
    
    from ml.load_model import load_model

    load_model(model_path, input_size=input_size)
    if is_placeholder_model():
        logger.warning(
            "Application started with a PLACEHOLDER model — predictions "
            "are not yet meaningful. Deploy the trained model to enable "
            "real predictions."
        )
