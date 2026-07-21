from flask import Blueprint, jsonify

from controllers import history_controller
from middleware.auth_middleware import require_auth

history_bp = Blueprint("history", __name__)


@history_bp.route("", methods=["GET"])
@require_auth
def list_history() -> tuple:
    body, status_code = history_controller.list_history()
    return jsonify(body), status_code


@history_bp.route("/search", methods=["GET"])
@require_auth
def search_history() -> tuple:
    body, status_code = history_controller.search_history()
    return jsonify(body), status_code


@history_bp.route("/<string:prediction_id>", methods=["GET"])
@require_auth
def get_prediction(prediction_id: str) -> tuple:
    body, status_code = history_controller.get_prediction(prediction_id)
    return jsonify(body), status_code


@history_bp.route("/<string:prediction_id>", methods=["DELETE"])
@require_auth
def delete_prediction(prediction_id: str) -> tuple:
    body, status_code = history_controller.delete_prediction(prediction_id)
    return jsonify(body), status_code