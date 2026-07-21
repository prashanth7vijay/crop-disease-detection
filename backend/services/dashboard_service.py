from collections import Counter
from typing import Any, Dict, List

from firebase.firestore_client import count_collection, query_collection
from models.prediction import FIRESTORE_COLLECTION_PREDICTIONS, Prediction
from services.user_service import get_user_profile
from utils.logger import get_logger

logger = get_logger(__name__)

_RECENT_WINDOW_SIZE = 50
_RECENT_PREDICTIONS_DISPLAY_COUNT = 5


def get_dashboard_stats(uid: str) -> Dict[str, Any]:
    
    profile = get_user_profile(uid)

    filters = [("uid", "==", uid)]
    total_predictions = count_collection(FIRESTORE_COLLECTION_PREDICTIONS, filters=filters)

    recent_raw = query_collection(
        FIRESTORE_COLLECTION_PREDICTIONS,
        filters=filters,
        order_by="createdAt",
        order_direction="DESCENDING",
        limit=_RECENT_WINDOW_SIZE,
        offset=0,
    )

    recent_predictions_full = [Prediction.from_firestore_dict(raw) for raw in recent_raw]

    top_diseases = _compute_top_diseases(recent_predictions_full)

    recent_for_display = [
        p.to_api_response_dict() for p in recent_predictions_full[:_RECENT_PREDICTIONS_DISPLAY_COUNT]
    ]

    from utils.timestamp_utils import firestore_timestamp_to_iso

    return {
        "totalPredictions": total_predictions,
        "recentPredictions": recent_for_display,
        "topDiseases": top_diseases,
        "memberSince": firestore_timestamp_to_iso(profile.get("createdAt")),
    }


def _compute_top_diseases(predictions: List[Prediction], top_n: int = 5) -> List[Dict[str, Any]]:
    
    counter = Counter(p.disease_name for p in predictions)
    return [
        {"diseaseName": name, "count": count}
        for name, count in counter.most_common(top_n)
    ]