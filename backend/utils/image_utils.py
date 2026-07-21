import io
from typing import Optional, Tuple

from PIL import Image, UnidentifiedImageError


class InvalidImageError(Exception):

    def __init__(self, message: str, error_code: str = "IMAGE_INVALID"):
        super().__init__(message)
        self.message = message
        self.error_code = error_code


def validate_and_open_image(
    image_bytes: bytes, allowed_extensions: Optional[list] = None
) -> Image.Image:
    
    if not image_bytes:
        raise InvalidImageError("Received an empty image payload.", "IMAGE_EMPTY")

    try:
        image = Image.open(io.BytesIO(image_bytes))
        image.verify()
        image = Image.open(io.BytesIO(image_bytes))
    except UnidentifiedImageError as exc:
        raise InvalidImageError(
            "The uploaded file could not be read as a valid image.",
            "IMAGE_UNREADABLE",
        ) from exc
    except Exception as exc:  # noqa: BLE001 - Pillow can raise various error types
        raise InvalidImageError(
            "The uploaded image appears to be corrupted.", "IMAGE_CORRUPTED"
        ) from exc

    if allowed_extensions:
        image_format = (image.format or "").lower()
        # Pillow reports "JPEG" for both .jpg/.jpeg — normalize before checking.
        normalized_format = "jpeg" if image_format == "jpg" else image_format
        allowed_normalized = {
            "jpeg" if ext.lower() == "jpg" else ext.lower()
            for ext in allowed_extensions
        }
        if normalized_format not in allowed_normalized:
            raise InvalidImageError(
                f"Unsupported image format '{image_format}'. "
                f"Allowed formats: {', '.join(allowed_extensions)}.",
                "IMAGE_FORMAT_UNSUPPORTED",
            )

    return image.convert("RGB")


def get_image_dimensions(image: Image.Image) -> Tuple[int, int]:
    return image.size


def validate_file_size(content_length_bytes: int, max_size_mb: int) -> None:
    max_bytes = max_size_mb * 1024 * 1024
    if content_length_bytes > max_bytes:
        raise InvalidImageError(
            f"Image exceeds the maximum allowed size of {max_size_mb}MB.",
            "IMAGE_TOO_LARGE",
        )