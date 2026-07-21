from typing import Any, Dict, Optional

import cloudinary
import cloudinary.uploader

from utils.logger import get_logger

logger = get_logger(__name__)

_cloudinary_configured: bool = False


class CloudinaryError(Exception):

    def __init__(self, message: str, error_code: str = "CLOUDINARY_ERROR"):
        super().__init__(message)
        self.message = message
        self.error_code = error_code


def configure_cloudinary(app_config: Any) -> None:

    global _cloudinary_configured

    if _cloudinary_configured:
        logger.debug("Cloudinary already configured — skipping re-configuration")
        return

    cloud_name = app_config.get("CLOUDINARY_CLOUD_NAME", "") or ""
    api_key = app_config.get("CLOUDINARY_API_KEY", "") or ""
    api_secret = app_config.get("CLOUDINARY_API_SECRET", "") or ""

    if not (cloud_name.strip() and api_key.strip() and api_secret.strip()):
        raise ValueError(
            "Cloudinary is not fully configured. Set CLOUDINARY_CLOUD_NAME, "
            "CLOUDINARY_API_KEY, and CLOUDINARY_API_SECRET."
        )

    cloudinary.config(
        cloud_name=cloud_name,
        api_key=api_key,
        api_secret=api_secret,
        secure=True,
    )
    _cloudinary_configured = True
    logger.info("Cloudinary SDK configured (cloud_name=%s)", cloud_name)


def delete_image(public_id: str) -> None:
    
    if not public_id:
        logger.warning("delete_image() called with an empty public_id — nothing to delete")
        return

    try:
        result: Optional[Dict[str, Any]] = cloudinary.uploader.destroy(public_id)
    except Exception as exc:  # noqa: BLE001 - surface any SDK/network error uniformly
        logger.error(
            "Cloudinary delete request failed",
            extra={"public_id": public_id, "error": str(exc)},
        )
        raise CloudinaryError(
            f"Failed to delete image '{public_id}' from Cloudinary."
        ) from exc

    status = result.get("result") if isinstance(result, dict) else None

    if status == "ok":
        logger.info("Deleted Cloudinary asset", extra={"public_id": public_id})
    elif status == "not found":
        logger.debug(
            "Cloudinary asset already absent, nothing to delete",
            extra={"public_id": public_id},
        )
    else:
        
        logger.warning(
            "Unexpected Cloudinary delete response",
            extra={"public_id": public_id, "result": result},
        )


def is_configured() -> bool:
    
    return _cloudinary_configured