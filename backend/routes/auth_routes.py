from flask import Blueprint, jsonify

from controllers import auth_controller
from middleware.auth_middleware import require_auth

auth_bp = Blueprint("auth", __name__)


@auth_bp.route("/profile", methods=["GET"])
@require_auth
def profile() -> tuple:
    body, status_code = auth_controller.get_profile()
    return jsonify(body), status_code