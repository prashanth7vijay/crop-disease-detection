from typing import Any, Dict, Tuple

from flask import current_app, g, request

from schemas.prediction_schema import PredictRequestSchema
from schemas.validation_helper import validate_request_data
from services import prediction_service
from utils.response_builder import success_response


def predict() -> Tuple[Dict[str, Any], int]:
    
    raw_data = request.get_json(silent=True) or {}
    validated = validate_request_data(PredictRequestSchema, raw_data)

    result = prediction_service.run_prediction(
        user=g.current_user,
        image_storage_path=validated.get("imageStoragePath"),
        image_url=validated.get("imageUrl"),
        max_upload_size_mb=current_app.config["MAX_UPLOAD_SIZE_MB"],
        allowed_extensions=current_app.config["ALLOWED_IMAGE_EXTENSIONS"],
        model_input_size=current_app.config["MODEL_INPUT_SIZE"],
        model_version=current_app.config["MODEL_VERSION"],
    )

    body, status_code = success_response(
        data=result, message="Prediction completed successfully.", status_code=201
    )
    return body, status_code