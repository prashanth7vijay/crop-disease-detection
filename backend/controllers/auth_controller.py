from typing import Any, Dict, Tuple

from flask import g

from services import user_service
from utils.response_builder import success_response


def get_profile() -> Tuple[Dict[str, Any], int]:
    
    profile = user_service.get_or_create_user_profile(g.current_user)

    from utils.timestamp_utils import firestore_timestamp_to_iso

    response_data = {
        "uid": profile.get("uid"),
        "email": profile.get("email"),
        "displayName": profile.get("displayName"),
        "predictionCount": profile.get("predictionCount", 0),
        "preferences": profile.get("preferences", {"theme": "light"}),
        "createdAt": firestore_timestamp_to_iso(profile.get("createdAt")),
        "lastLoginAt": firestore_timestamp_to_iso(profile.get("lastLoginAt")),
    }

    body, status_code = success_response(
        data=response_data, message="Profile retrieved successfully."
    )
    return body, status_code