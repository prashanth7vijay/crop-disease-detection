import os

from flask import Flask, jsonify

from config import get_config
from firebase.firebase_config import initialize_firebase
from middleware.error_handler import register_error_handlers
from utils.logger import setup_logging, get_logger

logger = get_logger(__name__)


def create_app(config_object=None) -> Flask:

    app = Flask(__name__)

    config_class = config_object or get_config()
    app.config.from_object(config_class)

    setup_logging(app.config)
    logger.info("Starting application in '%s' mode", os.getenv("FLASK_ENV", "development"))

    if not app.config.get("TESTING", False):
        initialize_firebase(app.config)
    else:
        logger.info("TESTING mode active — skipping real Firebase initialization")

    if not app.config.get("TESTING", False):
        from integrations.cloudinary_client import configure_cloudinary

        configure_cloudinary(app.config)
    else:
        logger.info("TESTING mode active — skipping Cloudinary configuration")

    if not app.config.get("TESTING", False):
        from ml.predict import initialize_model

        initialize_model(
            model_path=app.config["MODEL_PATH"],
            input_size=app.config["MODEL_INPUT_SIZE"],
        )
    else:
        logger.info("TESTING mode active — skipping ML model loading")

    from flask_cors import CORS
    """
    CORS(
        app,
        origins=app.config["ALLOWED_ORIGINS"],
        supports_credentials=True,
        methods=["GET", "POST", "DELETE", "OPTIONS"],
        allow_headers=["Content-Type", "Authorization", "X-Request-Id"],
    )
    """
    CORS(
        app,
        resources={
            r"/api/*": {
                "origins": "*"
            }
        }
    )

    _register_blueprints(app)

    register_error_handlers(app)

    logger.info("Application initialized successfully")
    return app


def _register_blueprints(app: Flask) -> None:

    from routes.health_routes import health_bp
    from routes.auth_routes import auth_bp
    from routes.prediction_routes import prediction_bp
    from routes.history_routes import history_bp
    from routes.dashboard_routes import dashboard_bp

    app.register_blueprint(health_bp, url_prefix="/api")
    app.register_blueprint(auth_bp, url_prefix="/api/auth")
    app.register_blueprint(prediction_bp, url_prefix="/api")
    app.register_blueprint(history_bp, url_prefix="/api/history")
    app.register_blueprint(dashboard_bp, url_prefix="/api/dashboard")


if __name__ == "__main__":
    flask_app = create_app()
    flask_app.run(
        host="0.0.0.0",
        port=flask_app.config["PORT"],
        debug=flask_app.config["DEBUG"],
    )