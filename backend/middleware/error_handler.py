import time
from typing import Tuple

from flask import Flask, Response, g, jsonify, request
from werkzeug.exceptions import HTTPException
from werkzeug.exceptions import RequestEntityTooLarge

from middleware.exceptions import AppError
from integrations.cloudinary_client import CloudinaryError
from utils.id_generator import generate_request_id
from utils.image_utils import InvalidImageError
from utils.logger import get_logger
from utils.response_builder import error_response
from utils.storage_downloader import StorageDownloadError

logger = get_logger(__name__)


def register_error_handlers(app: Flask) -> None:

    @app.before_request
    def _assign_request_id() -> None:
        """Assigns a unique request_id and records the start time for every request."""
        g.request_id = request.headers.get("X-Request-Id") or generate_request_id()
        g.request_start_time = time.time()

    @app.after_request
    def _log_request_completion(response: Response) -> Response:
        
        duration_ms = round((time.time() - getattr(g, "request_start_time", time.time())) * 1000, 2)
        logger.info(
            "Request completed",
            extra={
                "request_id": getattr(g, "request_id", None),
                "method": request.method,
                "path": request.path,
                "status_code": response.status_code,
                "duration_ms": duration_ms,
                "uid": getattr(getattr(g, "current_user", None), "uid", None),
            },
        )
        response.headers["X-Request-Id"] = getattr(g, "request_id", "")
        return response

    @app.errorhandler(AppError)
    def _handle_app_error(exc: AppError) -> Tuple[Response, int]:
        
        log_fn = logger.error if exc.status_code >= 500 else logger.warning
        log_fn(
            "Application error: %s",
            exc.message,
            extra={
                "error_code": exc.error_code,
                "status_code": exc.status_code,
                "request_id": getattr(g, "request_id", None),
            },
        )
        body, status_code = error_response(
            message=exc.message,
            error_code=exc.error_code,
            status_code=exc.status_code,
            details=exc.details,
        )
        return jsonify(body), status_code

    @app.errorhandler(InvalidImageError)
    def _handle_invalid_image_error(exc: InvalidImageError) -> Tuple[Response, int]:
        logger.warning(
            "Invalid image rejected: %s",
            exc.message,
            extra={"error_code": exc.error_code, "request_id": getattr(g, "request_id", None)},
        )
        body, status_code = error_response(
            message=exc.message, error_code=exc.error_code, status_code=422
        )
        return jsonify(body), status_code

    @app.errorhandler(StorageDownloadError)
    def _handle_storage_error(exc: StorageDownloadError) -> Tuple[Response, int]:
        logger.error(
            "Storage error: %s",
            exc.message,
            extra={"error_code": exc.error_code, "request_id": getattr(g, "request_id", None)},
        )
        body, status_code = error_response(
            message=exc.message, error_code=exc.error_code, status_code=502
        )
        return jsonify(body), status_code

    @app.errorhandler(CloudinaryError)
    def _handle_cloudinary_error(exc: CloudinaryError) -> Tuple[Response, int]:
        logger.error(
            "Cloudinary error: %s",
            exc.message,
            extra={"error_code": exc.error_code, "request_id": getattr(g, "request_id", None)},
        )
        body, status_code = error_response(
            message=exc.message, error_code=exc.error_code, status_code=502
        )
        return jsonify(body), status_code

    @app.errorhandler(RequestEntityTooLarge)
    def _handle_request_too_large(exc: RequestEntityTooLarge) -> Tuple[Response, int]:
        
        logger.warning("Request rejected: payload too large", extra={"request_id": getattr(g, "request_id", None)})
        body, status_code = error_response(
            message="The uploaded file exceeds the maximum allowed size.",
            error_code="PAYLOAD_TOO_LARGE",
            status_code=413,
        )
        return jsonify(body), status_code

    @app.errorhandler(HTTPException)
    def _handle_http_exception(exc: HTTPException) -> Tuple[Response, int]:
        
        body, status_code = error_response(
            message=exc.description or "An error occurred.",
            error_code=f"HTTP_{exc.code}",
            status_code=exc.code or 500,
        )
        return jsonify(body), status_code

    @app.errorhandler(Exception)
    def _handle_unexpected_exception(exc: Exception) -> Tuple[Response, int]:
        
        logger.error(
            "Unhandled exception: %s",
            str(exc),
            exc_info=True,
            extra={"request_id": getattr(g, "request_id", None), "path": request.path},
        )
        body, status_code = error_response(
            message="An unexpected error occurred. Please try again later.",
            error_code="INTERNAL_ERROR",
            status_code=500,
        )
        return jsonify(body), status_code