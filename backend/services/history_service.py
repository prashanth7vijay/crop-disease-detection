from typing import Any, Dict, List, Optional

from firebase.firestore_client import (
    count_collection,
    delete_document,
    get_document,
    query_collection,
)
from integrations.cloudinary_client import delete_image
from middleware.exceptions import ForbiddenError, NotFoundError
from models.prediction import FIRESTORE_COLLECTION_PREDICTIONS, Prediction
from services import user_service
from utils.logger import get_logger

logger = get_logger(__name__)


def get_history(uid: str, page: int = 1, limit: int = 10) -> Dict[str, Any]:
    
    page = max(page, 1)
    limit = max(min(limit, 100), 1)  # hard cap to prevent an abusive limit=100000 request
    offset = (page - 1) * limit

    filters = [("uid", "==", uid)]

    raw_items = query_collection(
        FIRESTORE_COLLECTION_PREDICTIONS,
        filters=filters,
        order_by="createdAt",
        order_direction="DESCENDING",
        limit=limit,
        offset=offset,
    )
    total_items = count_collection(FIRESTORE_COLLECTION_PREDICTIONS, filters=filters)
    total_pages = max((total_items + limit - 1) // limit, 1)

    items = [Prediction.from_firestore_dict(raw).to_api_response_dict() for raw in raw_items]

    return {
        "items": items,
        "pagination": {
            "page": page,
            "limit": limit,
            "totalItems": total_items,
            "totalPages": total_pages,
        },
    }


def search_history(
    uid: str,
    disease_name: Optional[str] = None,
    crop_type: Optional[str] = None,
    page: int = 1,
    limit: int = 10,
) -> Dict[str, Any]:
    
    page = max(page, 1)
    limit = max(min(limit, 100), 1)
    offset = (page - 1) * limit

    filters = [("uid", "==", uid)]
    if disease_name:
        filters.append(("diseaseName", "==", disease_name))
    if crop_type:
        filters.append(("cropType", "==", crop_type))

    raw_items = query_collection(
        FIRESTORE_COLLECTION_PREDICTIONS,
        filters=filters,
        order_by="createdAt",
        order_direction="DESCENDING",
        limit=limit,
        offset=offset,
    )
    total_items = count_collection(FIRESTORE_COLLECTION_PREDICTIONS, filters=filters)
    total_pages = max((total_items + limit - 1) // limit, 1)

    items = [Prediction.from_firestore_dict(raw).to_api_response_dict() for raw in raw_items]

    return {
        "items": items,
        "pagination": {
            "page": page,
            "limit": limit,
            "totalItems": total_items,
            "totalPages": total_pages,
        },
    }


def get_prediction_detail(uid: str, prediction_id: str) -> Dict[str, Any]:
    
    raw = get_document(FIRESTORE_COLLECTION_PREDICTIONS, prediction_id)
    if raw is None:
        raise NotFoundError(f"No prediction found with ID '{prediction_id}'.")

    if raw.get("uid") != uid:
        
        logger.warning(
            "Ownership mismatch on prediction access attempt",
            extra={"uid": uid, "prediction_id": prediction_id},
        )
        raise ForbiddenError("You do not have access to this prediction.")

    return Prediction.from_firestore_dict(raw).to_api_response_dict()


def delete_prediction(uid: str, prediction_id: str) -> None:
    
    raw = get_document(FIRESTORE_COLLECTION_PREDICTIONS, prediction_id)
    if raw is None:
        raise NotFoundError(f"No prediction found with ID '{prediction_id}'.")

    if raw.get("uid") != uid:
        logger.warning(
            "Ownership mismatch on prediction delete attempt",
            extra={"uid": uid, "prediction_id": prediction_id},
        )
        raise ForbiddenError("You do not have access to this prediction.")

    
    cloudinary_public_id = raw.get("imageStoragePath")
    if cloudinary_public_id:
        delete_image(cloudinary_public_id)

    delete_document(FIRESTORE_COLLECTION_PREDICTIONS, prediction_id)
    user_service.decrement_prediction_count(uid)

    logger.info("Prediction deleted", extra={"uid": uid, "prediction_id": prediction_id})