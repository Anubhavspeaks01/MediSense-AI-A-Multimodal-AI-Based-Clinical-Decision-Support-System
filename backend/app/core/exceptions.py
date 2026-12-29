"""Typed application exception hierarchy and consistent HTTP error mapping."""

from __future__ import annotations

from typing import Any


class AppError(Exception):
    """Base domain/application exception mapped to a consistent API response."""

    def __init__(
        self,
        message: str,
        *,
        error_code: str = "internal_error",
        status_code: int = 500,
        details: dict[str, Any] | None = None,
    ) -> None:
        super().__init__(message)
        self.message = message
        self.error_code = error_code
        self.status_code = status_code
        self.details = details or {}


class FileValidationError(AppError):
    """Raised when an uploaded file fails type, magic-byte, size, or dimension checks."""

    def __init__(self, message: str, *, details: dict[str, Any] | None = None) -> None:
        super().__init__(
            message,
            error_code="invalid_file",
            status_code=400,
            details=details,
        )


class PayloadTooLargeError(AppError):
    """Raised when an uploaded file exceeds configured byte limits."""

    def __init__(self, message: str, *, details: dict[str, Any] | None = None) -> None:
        super().__init__(
            message,
            error_code="file_too_large",
            status_code=413,
            details=details,
        )


class UnsupportedMediaError(AppError):
    """Raised when an uploaded file has an unsupported format or MIME type."""

    def __init__(self, message: str, *, details: dict[str, Any] | None = None) -> None:
        super().__init__(
            message,
            error_code="unsupported_media_type",
            status_code=415,
            details=details,
        )


class ModuleNotConfiguredError(AppError):
    """Raised when optional weights, OCR engines, vector indices, or API keys are missing."""

    def __init__(
        self,
        message: str,
        *,
        error_code: str = "module_not_configured",
        details: dict[str, Any] | None = None,
    ) -> None:
        super().__init__(
            message,
            error_code=error_code,
            status_code=503,
            details=details,
        )


class ExternalProviderError(AppError):
    """Raised when an external LLM provider returns an error or times out."""

    def __init__(
        self,
        message: str,
        *,
        status_code: int = 502,
        details: dict[str, Any] | None = None,
    ) -> None:
        super().__init__(
            message,
            error_code="external_provider_error",
            status_code=status_code,
            details=details,
        )


class RateLimitError(AppError):
    """Raised when an upstream LLM provider throttles requests."""

    def __init__(self, message: str, *, details: dict[str, Any] | None = None) -> None:
        super().__init__(
            message,
            error_code="rate_limit_exceeded",
            status_code=429,
            details=details,
        )
