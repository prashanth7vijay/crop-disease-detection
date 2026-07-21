from flask import Blueprint, jsonify

from controllers import health_controller

health_bp = Blueprint("health", __name__)


@health_bp.route("/health", methods=["GET"])
def health() -> tuple:
    body, status_code = health_controller.get_health()
    return jsonify(body), status_code