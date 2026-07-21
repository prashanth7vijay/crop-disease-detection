from flask import Blueprint, jsonify

from controllers import dashboard_controller
from middleware.auth_middleware import require_auth

dashboard_bp = Blueprint("dashboard", __name__)


@dashboard_bp.route("/stats", methods=["GET"])
@require_auth
def stats() -> tuple:
    body, status_code = dashboard_controller.get_stats()
    return jsonify(body), status_code