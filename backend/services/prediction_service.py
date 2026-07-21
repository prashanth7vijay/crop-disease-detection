from typing import Any, Dict, List, Optional

from firebase.firestore_client import create_document
from ml.predict import predict as run_inference
from models.prediction import FIRESTORE_COLLECTION_PREDICTIONS, Prediction
from models.user import AuthenticatedUser
from services import user_service
from utils.id_generator import generate_prediction_id
from utils.image_utils import validate_and_open_image, validate_file_size
from utils.logger import get_logger
from utils.storage_downloader import download_image_bytes

logger = get_logger(__name__)


def run_prediction(
    user: AuthenticatedUser,
    image_storage_path: Optional[str],
    image_url: Optional[str],
    max_upload_size_mb: int,
    allowed_extensions: List[str],
    model_input_size: int,
    model_version: str,
) -> Dict[str, Any]:
    
    logger.info(
        "Starting prediction workflow",
        extra={"uid": user.uid, "image_storage_path": image_storage_path},
    )

    user_service.get_or_create_user_profile(user)

    image_bytes = download_image_bytes(image_url=image_url)

    validate_file_size(len(image_bytes), max_upload_size_mb)
    image = validate_and_open_image(image_bytes, allowed_extensions)

    inference_result = run_inference(image, input_size=model_input_size)

    prediction_id = generate_prediction_id()
    prediction = Prediction(
        prediction_id=prediction_id,
        uid=user.uid,
        user_email=user.email,
        image_url=image_url or "",
        image_storage_path=image_storage_path or "",
        disease_name=inference_result["disease_name"],
        crop_type=inference_result["crop_type"],
        confidence=inference_result["confidence"],
        top_predictions=inference_result["top_predictions"],
        model_version=model_version,
        processing_time_ms=inference_result["processing_time_ms"],
    )
    create_document(
        FIRESTORE_COLLECTION_PREDICTIONS, prediction_id, prediction.to_firestore_dict()
    )

    user_service.increment_prediction_count(user.uid)

    logger.info(
        "Prediction workflow completed",
        extra={
            "uid": user.uid,
            "prediction_id": prediction_id,
            "disease_name": prediction.disease_name,
            "confidence": prediction.confidence,
        },
    )

    response = prediction.to_api_response_dict()
    response["isPlaceholderModel"] = inference_result.get("is_placeholder_model", False)
    return response