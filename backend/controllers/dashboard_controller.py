from typing import Any, Dict, Tuple

from flask import g

from services import dashboard_service
from utils.response_builder import success_response


def get_stats() -> Tuple[Dict[str, Any], int]:
    
    result = dashboard_service.get_dashboard_stats(uid=g.current_user.uid)
    body, status_code = success_response(
        data=result, message="Dashboard stats retrieved successfully."
    )
    return body, status_code