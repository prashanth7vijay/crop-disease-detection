import functools
from typing import Any, Callable

from firebase_admin import auth as firebase_auth
from flask import g, request

from middleware.exceptions import AuthError
from utils.logger import get_logger

logger = get_logger(__name__)


def _extract_bearer_token() -> str:
    
    auth_header = request.headers.get("Authorization", "")

    if not auth_header:
        raise AuthError(
            "Missing Authorization header. Include 'Authorization: Bearer <token>'.",
            error_code="AUTH_HEADER_MISSING",
        )

    parts = auth_header.split(" ")
    if len(parts) != 2 or parts[0] != "Bearer":
        raise AuthError(
            "Malformed Authorization header. Expected format: 'Bearer <token>'.",
            error_code="AUTH_HEADER_MALFORMED",
        )

    return parts[1]


def _verify_token(id_token: str) -> dict:
    
    try:
        
        return firebase_auth.verify_id_token(id_token, check_revoked=True)
    except firebase_auth.ExpiredIdTokenError as exc:
        raise AuthError(
            "Your session has expired. Please log in again.",
            error_code="AUTH_TOKEN_EXPIRED",
        ) from exc
    except firebase_auth.RevokedIdTokenError as exc:
        raise AuthError(
            "Your session has been revoked. Please log in again.",
            error_code="AUTH_TOKEN_REVOKED",
        ) from exc
    except firebase_auth.InvalidIdTokenError as exc:
        raise AuthError(
            "Invalid authentication token.", error_code="AUTH_TOKEN_INVALID"
        ) from exc
    except firebase_auth.CertificateFetchError as exc:
        
        logger.error("Failed to fetch Firebase certificates for token verification")
        raise AuthError(
            "Unable to verify authentication at this time. Please try again.",
            error_code="AUTH_VERIFICATION_UNAVAILABLE",
        ) from exc
    except Exception as exc:  # noqa: BLE001 - catch-all for any unexpected SDK error
        logger.error("Unexpected error during token verification: %s", str(exc))
        raise AuthError(
            "Invalid authentication token.", error_code="AUTH_TOKEN_INVALID"
        ) from exc


def require_auth(view_function: Callable) -> Callable:
    

    @functools.wraps(view_function)
    def wrapped_view(*args: Any, **kwargs: Any) -> Any:
        
        from models.user import AuthenticatedUser

        id_token = _extract_bearer_token()
        decoded_token = _verify_token(id_token)

        g.current_user = AuthenticatedUser.from_decoded_token(decoded_token)
        logger.info(
            "Authenticated request",
            extra={"uid": g.current_user.uid, "endpoint": request.path},
        )

        return view_function(*args, **kwargs)

    return wrapped_view