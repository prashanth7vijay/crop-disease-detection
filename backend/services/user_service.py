from datetime import datetime, timezone
from typing import Any, Dict

from google.cloud import firestore as firestore_sdk

from firebase.firestore_client import (
    create_document,
    get_document,
    update_document,
)
from models.user import AuthenticatedUser
from utils.logger import get_logger

logger = get_logger(__name__)

FIRESTORE_COLLECTION_USERS = "users"


def get_or_create_user_profile(user: AuthenticatedUser) -> Dict[str, Any]:
    
    existing = get_document(FIRESTORE_COLLECTION_USERS, user.uid)

    if existing is not None:
        update_document(
            FIRESTORE_COLLECTION_USERS,
            user.uid,
            {"lastLoginAt": datetime.now(timezone.utc)},
        )
        existing["lastLoginAt"] = datetime.now(timezone.utc)
        return existing

    profile = {
        "uid": user.uid,
        "email": user.email,
        "displayName": user.display_name,
        "createdAt": datetime.now(timezone.utc),
        "lastLoginAt": datetime.now(timezone.utc),
        "predictionCount": 0,
        "preferences": {"theme": "light"},
    }
    create_document(FIRESTORE_COLLECTION_USERS, user.uid, profile)
    logger.info("Created new user profile", extra={"uid": user.uid})
    return profile


def increment_prediction_count(uid: str) -> None:
    
    update_document(
        FIRESTORE_COLLECTION_USERS,
        uid,
        {"predictionCount": firestore_sdk.Increment(1)},
    )


def decrement_prediction_count(uid: str) -> None:
    
    update_document(
        FIRESTORE_COLLECTION_USERS,
        uid,
        {"predictionCount": firestore_sdk.Increment(-1)},
    )


def get_user_profile(uid: str) -> Dict[str, Any]:
    
    profile = get_document(FIRESTORE_COLLECTION_USERS, uid)
    if profile is None:
        return {
            "uid": uid,
            "email": None,
            "displayName": None,
            "predictionCount": 0,
            "preferences": {"theme": "light"},
        }
    return profile