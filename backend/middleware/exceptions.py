from typing import Any, Dict, Optional


class AppError(Exception):
    
    error_code: str = "APPLICATION_ERROR"
    status_code: int = 500

    def __init__(
        self,
        message: str,
        error_code: Optional[str] = None,
        status_code: Optional[int] = None,
        details: Optional[Dict[str, Any]] = None,
    ):
        super().__init__(message)
        self.message = message
        if error_code is not None:
            self.error_code = error_code
        if status_code is not None:
            self.status_code = status_code
        self.details = details


class AuthError(AppError):

    error_code = "AUTH_ERROR"
    status_code = 401


class ForbiddenError(AppError):

    error_code = "FORBIDDEN"
    status_code = 403


class ValidationError(AppError):

    error_code = "VALIDATION_ERROR"
    status_code = 422


class NotFoundError(AppError):

    error_code = "NOT_FOUND"
    status_code = 404


class RateLimitExceededError(AppError):

    error_code = "RATE_LIMIT_EXCEEDED"
    status_code = 429


class InferenceError(AppError):

    error_code = "INFERENCE_FAILED"
    status_code = 500


class StorageError(AppError):

    error_code = "STORAGE_ERROR"
    status_code = 502


class DatabaseError(AppError):

    error_code = "DATABASE_ERROR"
    status_code = 502