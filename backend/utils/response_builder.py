from typing import Any, Dict, Optional, Tuple

from flask import g

from utils.id_generator import generate_request_id
from utils.timestamp_utils import current_utc_iso


def _resolve_request_id() -> str:
    return getattr(g, "request_id", None) or generate_request_id()


def success_response(
    data: Optional[Any] = None,
    message: str = "Success",
    status_code: int = 200,
) -> Tuple[Dict[str, Any], int]:
    
    body = {
        "success": True,
        "message": message,
        "data": data,
        "timestamp": current_utc_iso(),
        "request_id": _resolve_request_id(),
    }
    return body, status_code


def error_response(
    message: str,
    error_code: str,
    status_code: int = 400,
    details: Optional[Dict[str, Any]] = None,
) -> Tuple[Dict[str, Any], int]:
    
    body: Dict[str, Any] = {
        "success": False,
        "message": message,
        "error_code": error_code,
        "timestamp": current_utc_iso(),
        "request_id": _resolve_request_id(),
    }
    if details is not None:
        body["details"] = details
    return body, status_code