import os
from typing import List, Type

from dotenv import load_dotenv

load_dotenv()


def _get_bool(env_var: str, default: bool = False) -> bool:
    value = os.getenv(env_var)
    if value is None:
        return default
    return value.strip().lower() in ("true", "1", "yes", "on")


def _get_list(env_var: str, default: str = "") -> List[str]:

    raw_value = os.getenv(env_var, default)
    return [item.strip() for item in raw_value.split(",") if item.strip()]


class BaseConfig:
    SECRET_KEY: str = os.getenv("SECRET_KEY", "dev-only-insecure-default-key")
    PORT: int = int(os.getenv("PORT", "5000"))

    FIREBASE_SERVICE_ACCOUNT_PATH: str = os.getenv(
        "FIREBASE_SERVICE_ACCOUNT_PATH", "./firebase/serviceAccountKey.json"
    )
    FIREBASE_SERVICE_ACCOUNT_JSON: str = os.getenv("FIREBASE_SERVICE_ACCOUNT_JSON", "")
    FIREBASE_PROJECT_ID: str = os.getenv("FIREBASE_PROJECT_ID", "")
    FIREBASE_STORAGE_BUCKET: str = os.getenv("FIREBASE_STORAGE_BUCKET", "")

    CLOUDINARY_CLOUD_NAME: str = os.getenv("CLOUDINARY_CLOUD_NAME", "")
    CLOUDINARY_API_KEY: str = os.getenv("CLOUDINARY_API_KEY", "")
    CLOUDINARY_API_SECRET: str = os.getenv("CLOUDINARY_API_SECRET", "")

    ALLOWED_ORIGINS: List[str] = _get_list(
        "ALLOWED_ORIGINS", "http://localhost:5173"
    )

    MODEL_PATH: str = os.getenv(
        "MODEL_PATH", "./ml/artifacts/crop_disease_efficientnetb0.keras"
    )
    MODEL_VERSION: str = os.getenv("MODEL_VERSION", "v0.1.0-placeholder")
    MODEL_INPUT_SIZE: int = int(os.getenv("MODEL_INPUT_SIZE", "160"))

    MAX_UPLOAD_SIZE_MB: int = int(os.getenv("MAX_UPLOAD_SIZE_MB", "10"))
    MAX_CONTENT_LENGTH: int = int(
        os.getenv("MAX_CONTENT_LENGTH_BYTES", str(10 * 1024 * 1024))
    )
    ALLOWED_IMAGE_EXTENSIONS: List[str] = _get_list(
        "ALLOWED_IMAGE_EXTENSIONS", "jpg,jpeg,png"
    )
    REQUEST_TIMEOUT_SECONDS: int = int(os.getenv("REQUEST_TIMEOUT_SECONDS", "15"))

    RATE_LIMIT_PREDICT_PER_MINUTE: int = int(
        os.getenv("RATE_LIMIT_PREDICT_PER_MINUTE", "10")
    )

    LOG_LEVEL: str = os.getenv("LOG_LEVEL", "INFO")
    LOG_DIR: str = os.getenv("LOG_DIR", "./logs")
    LOG_FILE_MAX_BYTES: int = int(os.getenv("LOG_FILE_MAX_BYTES", str(5 * 1024 * 1024)))
    LOG_FILE_BACKUP_COUNT: int = int(os.getenv("LOG_FILE_BACKUP_COUNT", "5"))

    DEBUG: bool = False
    TESTING: bool = False


class DevelopmentConfig(BaseConfig):
    DEBUG: bool = True


class ProductionConfig(BaseConfig):
    DEBUG: bool = False


class TestingConfig(BaseConfig):

    TESTING: bool = True
    DEBUG: bool = True
    FIREBASE_PROJECT_ID: str = "test-project"
    FIREBASE_STORAGE_BUCKET: str = "test-project.appspot.com"
    CLOUDINARY_CLOUD_NAME: str = "test-cloud"
    CLOUDINARY_API_KEY: str = "test-api-key"
    CLOUDINARY_API_SECRET: str = "test-api-secret"


def get_config() -> Type[BaseConfig]:
    env = os.getenv("FLASK_ENV", "development").strip().lower()

    if env == "production":
        return ProductionConfig
    if env == "testing":
        return TestingConfig
    return DevelopmentConfig