import requests

from utils.logger import get_logger

logger = get_logger(__name__)


class StorageDownloadError(Exception):

    def __init__(self, message: str, error_code: str = "STORAGE_DOWNLOAD_FAILED"):
        super().__init__(message)
        self.message = message
        self.error_code = error_code


def download_image_bytes(image_url: str, timeout_seconds: int = 15) -> bytes:
    
    if not image_url:
        raise StorageDownloadError(
            "No image_url was provided.", "STORAGE_PATH_MISSING"
        )

    try:
        response = requests.get(image_url, timeout=timeout_seconds)
        response.raise_for_status()
        return response.content
    except requests.RequestException as exc:
        logger.error(
            "Image download failed", extra={"image_url": image_url, "error": str(exc)}
        )
        raise StorageDownloadError(
            "Failed to download the image from the provided URL.",
            "STORAGE_DOWNLOAD_FAILED",
        ) from exc