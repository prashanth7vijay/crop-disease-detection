from typing import Any, Dict, List, Optional, Tuple

from google.cloud.firestore_v1.base_query import FieldFilter
from google.cloud.firestore_v1.query import Query as FirestoreQuery

from firebase.firebase_config import get_firestore_client
from middleware.exceptions import DatabaseError, NotFoundError
from utils.logger import get_logger

logger = get_logger(__name__)


def create_document(collection: str, document_id: str, data: Dict[str, Any]) -> None:
    """Creates (or overwrites) a document at the given collection/ID."""
    try:
        get_firestore_client().collection(collection).document(document_id).set(data)
    except Exception as exc:  # noqa: BLE001
        logger.error(
            "Firestore create failed",
            extra={"collection": collection, "document_id": document_id, "error": str(exc)},
        )
        raise DatabaseError(f"Failed to save data to '{collection}'.") from exc


def get_document(collection: str, document_id: str) -> Optional[Dict[str, Any]]:
    """Fetches a single document's data by ID, returning None if absent."""
    try:
        snapshot = get_firestore_client().collection(collection).document(document_id).get()
        if not snapshot.exists:
            return None
        data = snapshot.to_dict() or {}
        data["_id"] = snapshot.id
        return data
    except Exception as exc:  # noqa: BLE001
        logger.error(
            "Firestore get failed",
            extra={"collection": collection, "document_id": document_id, "error": str(exc)},
        )
        raise DatabaseError(f"Failed to read data from '{collection}'.") from exc


def get_document_or_raise(collection: str, document_id: str, not_found_message: str) -> Dict[str, Any]:
    """Fetches a document, raising NotFoundError if it doesn't exist."""
    data = get_document(collection, document_id)
    if data is None:
        raise NotFoundError(not_found_message)
    return data


def update_document(collection: str, document_id: str, updates: Dict[str, Any]) -> None:
    """Applies a partial update (merge) to an existing document."""
    try:
        get_firestore_client().collection(collection).document(document_id).update(updates)
    except Exception as exc:  # noqa: BLE001
        logger.error(
            "Firestore update failed",
            extra={"collection": collection, "document_id": document_id, "error": str(exc)},
        )
        raise DatabaseError(f"Failed to update data in '{collection}'.") from exc


def delete_document(collection: str, document_id: str) -> None:
    
    try:
        get_firestore_client().collection(collection).document(document_id).delete()
    except Exception as exc:  # noqa: BLE001
        logger.error(
            "Firestore delete failed",
            extra={"collection": collection, "document_id": document_id, "error": str(exc)},
        )
        raise DatabaseError(f"Failed to delete data from '{collection}'.") from exc


def query_collection(
    collection: str,
    filters: Optional[List[Tuple[str, str, Any]]] = None,
    order_by: Optional[str] = None,
    order_direction: str = "DESCENDING",
    limit: int = 20,
    offset: int = 0,
) -> List[Dict[str, Any]]:
    
    try:
        query = get_firestore_client().collection(collection)

        for field, operator, value in filters or []:
            query = query.where(filter=FieldFilter(field, operator, value))

        if order_by:
            direction_value = (
                FirestoreQuery.DESCENDING
                if order_direction == "DESCENDING"
                else FirestoreQuery.ASCENDING
            )
            query = query.order_by(order_by, direction=direction_value)

        query = query.offset(offset).limit(limit)

        results = []
        for snapshot in query.stream():
            data = snapshot.to_dict() or {}
            data["_id"] = snapshot.id
            results.append(data)
        return results

    except Exception as exc:  # noqa: BLE001
        import traceback

        print("\n========== FIRESTORE QUERY EXCEPTION ==========")
        traceback.print_exc()
        print("Exception:", repr(exc))
        print("==============================================\n")

        logger.error(
            "Firestore query failed",
            extra={
                "collection": collection,
                "error": str(exc),
            },
        )
        raise DatabaseError(f"Failed to query '{collection}'.") from exc

def count_collection(collection: str, filters: Optional[List[Tuple[str, str, Any]]] = None) -> int:
    
    try:
        query = get_firestore_client().collection(collection)
        for field, operator, value in filters or []:
            query = query.where(filter=FieldFilter(field, operator, value))
        aggregation_result = query.count().get()
        return int(aggregation_result[0][0].value)
    except Exception as exc:  # noqa: BLE001
        logger.error("Firestore count query failed", extra={"collection": collection, "error": str(exc)})
        raise DatabaseError(f"Failed to count documents in '{collection}'.") from exc