"""Structured, privacy-safe logging configuration for MediSense AI."""

from __future__ import annotations

import json
import logging
import sys
from datetime import UTC, datetime
from typing import Any

# Fields that must never be emitted in logs to prevent leaking PHI or secrets.
_REDACTED_KEYS = frozenset(
    {
        "api_key",
        "llm_api_key",
        "authorization",
        "token",
        "password",
        "secret",
        "query",
        "raw_text",
        "ocr_text",
        "patient_name",
        "file_bytes",
    }
)


class StructuredJsonFormatter(logging.Formatter):
    """Format log records as single-line JSON with basic PHI/secret redaction."""

    def format(self, record: logging.LogRecord) -> str:
        payload: dict[str, Any] = {
            "timestamp": datetime.now(UTC).isoformat(),
            "level": record.levelname,
            "logger": record.name,
            "message": record.getMessage(),
        }
        extra_fields = getattr(record, "structured_fields", None)
        if isinstance(extra_fields, dict):
            for key, value in extra_fields.items():
                if key.lower() in _REDACTED_KEYS:
                    payload[key] = "[REDACTED]"
                else:
                    payload[key] = value
        if record.exc_info:
            payload["exception"] = self.formatException(record.exc_info)
        return json.dumps(payload, default=str, ensure_ascii=False)


def configure_logging(level: str = "INFO") -> None:
    """Configure root logger with structured JSON output on stdout."""
    root_logger = logging.getLogger()
    root_logger.setLevel(getattr(logging, level.upper(), logging.INFO))

    handler = logging.StreamHandler(sys.stdout)
    handler.setFormatter(StructuredJsonFormatter())

    root_logger.handlers.clear()
    root_logger.addHandler(handler)

    # Reduce noisy third-party loggers.
    logging.getLogger("uvicorn.access").setLevel(logging.WARNING)
    logging.getLogger("httpx").setLevel(logging.WARNING)


def get_logger(name: str) -> logging.Logger:
    """Return a named application logger."""
    return logging.getLogger(name)
