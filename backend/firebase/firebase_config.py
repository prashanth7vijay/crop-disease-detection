import json
from typing import Any, Optional

import firebase_admin
from firebase_admin import credentials, firestore

from utils.logger import get_logger

logger = get_logger(__name__)

# Module-level flag guarding against double-initialization.
_firebase_initialized: bool = False

# Module-level singleton client handle, populated by initialize_firebase().
_firestore_client: Optional[Any] = None


def initialize_firebase(app_config: Any) -> None:
   
    global _firebase_initialized, _firestore_client

    if _firebase_initialized:
        logger.debug("Firebase already initialized — skipping re-initialization")
        return

    cred = _load_credentials(app_config)
    firebase_admin.initialize_app(cred)

    _firestore_client = firestore.client()

    _firebase_initialized = True
    logger.info(
        "Firebase Admin SDK initialized (project=%s)",
        app_config.get("FIREBASE_PROJECT_ID", "unknown"),
    )


def _load_credentials(app_config: Any) -> credentials.Base:
    
    inline_json: str = app_config.get("FIREBASE_SERVICE_ACCOUNT_JSON", "") or ""

    if inline_json.strip():
        try:
            service_account_info = json.loads(inline_json)
        except json.JSONDecodeError as exc:
            raise ValueError(
                "FIREBASE_SERVICE_ACCOUNT_JSON is set but is not valid JSON. "
                "Check that the entire service account file contents were "
                "copied correctly into the environment variable."
            ) from exc
        logger.debug("Loading Firebase credentials from inline JSON env var")
        return credentials.Certificate(service_account_info)

    file_path: str = app_config.get("FIREBASE_SERVICE_ACCOUNT_PATH", "") or ""
    if file_path.strip():
        logger.debug("Loading Firebase credentials from file: %s", file_path)
        return credentials.Certificate(file_path)

    raise ValueError(
        "No Firebase credentials configured. Set either "
        "FIREBASE_SERVICE_ACCOUNT_JSON or FIREBASE_SERVICE_ACCOUNT_PATH."
    )


def get_firestore_client() -> Any:
    
    if _firestore_client is None:
        raise RuntimeError(
            "Firestore client requested before Firebase was initialized. "
            "Ensure initialize_firebase() has been called (this happens "
            "automatically in create_app() outside of TESTING mode)."
        )
    return _firestore_client