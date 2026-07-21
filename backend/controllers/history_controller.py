from typing import Any, Dict, Tuple

from flask import g, request

from schemas.history_schema import HistoryQuerySchema, HistorySearchQuerySchema
from schemas.validation_helper import validate_request_data
from services import history_service
from utils.response_builder import success_response


def list_history() -> Tuple[Dict[str, Any], int]:
    
    validated = validate_request_data(HistoryQuerySchema, request.args.to_dict())
    result = history_service.get_history(
        uid=g.current_user.uid, page=validated["page"], limit=validated["limit"]
    )
    body, status_code = success_response(data=result, message="History retrieved successfully.")
    return body, status_code


def search_history() -> Tuple[Dict[str, Any], int]:
    
    validated = validate_request_data(HistorySearchQuerySchema, request.args.to_dict())
    result = history_service.search_history(
        uid=g.current_user.uid,
        disease_name=validated.get("diseaseName"),
        crop_type=validated.get("cropType"),
        page=validated["page"],
        limit=validated["limit"],
    )
    body, status_code = success_response(data=result, message="Search completed successfully.")
    return body, status_code


def get_prediction(prediction_id: str) -> Tuple[Dict[str, Any], int]:
    
    result = history_service.get_prediction_detail(
        uid=g.current_user.uid, prediction_id=prediction_id
    )
    body, status_code = success_response(data=result, message="Prediction retrieved successfully.")
    return body, status_code


def delete_prediction(prediction_id: str) -> Tuple[Dict[str, Any], int]:
   
    history_service.delete_prediction(uid=g.current_user.uid, prediction_id=prediction_id)
    body, status_code = success_response(data=None, message="Prediction deleted successfully.")
    return body, status_code