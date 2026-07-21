from typing import Any, Dict, Tuple

from flask import current_app

from utils.response_builder import success_response


def get_health() -> Tuple[Dict[str, Any], int]:
    
    from ml.load_model import get_loaded_model_path, is_placeholder_model

    model_status = {
        "isPlaceholderModel": is_placeholder_model(),
        "modelPath": get_loaded_model_path(),
        "modelVersion": current_app.config.get("MODEL_VERSION"),
    }

    body, status_code = success_response(
        data={"status": "healthy", "model": model_status},
        message="Service is healthy.",
    )
    return body, status_code