import json
import logging
import os
import sys
from datetime import datetime, timezone
from logging.handlers import RotatingFileHandler
from typing import Any, Dict

_logging_configured: bool = False


class JsonFormatter(logging.Formatter):
    
    _RESERVED_ATTRS = {
        "name", "msg", "args", "levelname", "levelno", "pathname", "filename",
        "module", "exc_info", "exc_text", "stack_info", "lineno", "funcName",
        "created", "msecs", "relativeCreated", "thread", "threadName",
        "processName", "process", "message", "asctime",
    }

    def format(self, record: logging.LogRecord) -> str:
        
        log_entry: Dict[str, Any] = {
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "level": record.levelname,
            "logger": record.name,
            "message": record.getMessage(),
        }

        if record.exc_info:
            log_entry["exception"] = self.formatException(record.exc_info)

        # Merge any extra fields the caller attached via `extra={...}`.
        for key, value in record.__dict__.items():
            if key not in self._RESERVED_ATTRS and not key.startswith("_"):
                log_entry[key] = value

        return json.dumps(log_entry, default=str)


def setup_logging(app_config: Any) -> None:
    
    global _logging_configured
    if _logging_configured:
        return

    log_level_name: str = app_config.get("LOG_LEVEL", "INFO")
    log_level: int = getattr(logging, log_level_name.upper(), logging.INFO)

    log_dir: str = app_config.get("LOG_DIR", "./logs")
    os.makedirs(log_dir, exist_ok=True)

    root_logger = logging.getLogger()
    root_logger.setLevel(log_level)

    root_logger.handlers.clear()

    formatter = JsonFormatter()

    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setFormatter(formatter)
    root_logger.addHandler(console_handler)

    error_log_path = os.path.join(log_dir, "app.log")
    file_handler = RotatingFileHandler(
        error_log_path,
        maxBytes=int(app_config.get("LOG_FILE_MAX_BYTES", 5 * 1024 * 1024)),
        backupCount=int(app_config.get("LOG_FILE_BACKUP_COUNT", 5)),
    )
    file_handler.setFormatter(formatter)
    root_logger.addHandler(file_handler)

    error_only_path = os.path.join(log_dir, "error.log")
    error_file_handler = RotatingFileHandler(
        error_only_path,
        maxBytes=int(app_config.get("LOG_FILE_MAX_BYTES", 5 * 1024 * 1024)),
        backupCount=int(app_config.get("LOG_FILE_BACKUP_COUNT", 5)),
    )
    error_file_handler.setFormatter(formatter)
    error_file_handler.setLevel(logging.ERROR)
    root_logger.addHandler(error_file_handler)

    logging.getLogger("werkzeug").setLevel(logging.WARNING)
    logging.getLogger("urllib3").setLevel(logging.WARNING)

    _logging_configured = True


def get_logger(name: str) -> logging.Logger:
    return logging.getLogger(name)