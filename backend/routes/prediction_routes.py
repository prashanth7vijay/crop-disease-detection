from flask import Blueprint, jsonify

from controllers import prediction_controller
from middleware.auth_middleware import require_auth

prediction_bp = Blueprint("prediction", __name__)


@prediction_bp.route("/predict", methods=["POST"])
@require_auth
def predict() -> tuple:
    body, status_code = prediction_controller.predict()
    return jsonify(body), status_code