"""FastAPI application factory for MediSense AI."""

from __future__ import annotations

from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from fastapi import FastAPI, HTTPException, Request
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from backend.app.api.v1 import chatbot, health, laboratory, system, xray
from backend.app.core.config import Settings, get_settings
from backend.app.core.exceptions import AppError
from backend.app.core.logging import configure_logging, get_logger
from backend.app.middleware.request_logging import RequestLoggingMiddleware
from backend.app.schemas.common import ErrorDetail, ErrorResponse
from backend.app.services.container import build_container

logger = get_logger("medisense.app")


def _error_response(
    *,
    request: Request,
    status_code: int,
    code: str,
    message: str,
    details: dict | None = None,
) -> JSONResponse:
    request_id = getattr(request.state, "request_id", None)
    body = ErrorResponse(
        error=ErrorDetail(code=code, message=message, details=details or {}),
        request_id=request_id,
    )
    return JSONResponse(status_code=status_code, content=body.model_dump(mode="json"))


def create_app(settings: Settings | None = None) -> FastAPI:
    """Construct and configure the FastAPI application instance."""
    resolved = settings or get_settings()
    configure_logging(resolved.log_level)

    @asynccontextmanager
    async def lifespan(app: FastAPI) -> AsyncIterator[None]:
        app.state.services = build_container(resolved)
        logger.info(
            "application_started",
            extra={
                "structured_fields": {
                    "app_name": resolved.app_name,
                    "version": resolved.app_version,
                    "environment": resolved.app_env,
                }
            },
        )
        yield
        logger.info("application_stopped")

    app = FastAPI(
        title=resolved.app_name,
        version=resolved.app_version,
        description=(
            "Modular REST API for MediSense AI — an academic multimodal clinical "
            "decision-support prototype integrating Chest X-ray Analysis, Laboratory Report "
            "Intelligence, and a Bilingual (Hindi/English) Medical RAG Chatbot."
        ),
        openapi_url="/openapi.json",
        docs_url="/docs",
        redoc_url="/redoc",
        lifespan=lifespan,
    )

    app.add_middleware(RequestLoggingMiddleware)
    app.add_middleware(
        CORSMiddleware,
        allow_origins=resolved.cors_origin_list,
        allow_credentials=True,
        allow_methods=["GET", "POST", "OPTIONS"],
        allow_headers=["*"],
    )

    @app.exception_handler(AppError)
    async def _handle_app_error(request: Request, exc: AppError) -> JSONResponse:
        return _error_response(
            request=request,
            status_code=exc.status_code,
            code=exc.error_code,
            message=exc.message,
            details=exc.details,
        )

    @app.exception_handler(RequestValidationError)
    async def _handle_validation_error(
        request: Request, exc: RequestValidationError
    ) -> JSONResponse:
        return _error_response(
            request=request,
            status_code=422,
            code="validation_error",
            message="Request payload failed validation.",
            details={"errors": exc.errors()},
        )

    @app.exception_handler(HTTPException)
    async def _handle_http_exception(request: Request, exc: HTTPException) -> JSONResponse:
        return _error_response(
            request=request,
            status_code=exc.status_code,
            code="http_error",
            message=str(exc.detail),
        )

    @app.exception_handler(Exception)
    async def _handle_unexpected(request: Request, _exc: Exception) -> JSONResponse:
        return _error_response(
            request=request,
            status_code=500,
            code="internal_error",
            message="An unexpected server error occurred.",
        )

    prefix = resolved.api_v1_prefix
    app.include_router(health.router, prefix=prefix)
    app.include_router(system.router, prefix=prefix)
    app.include_router(xray.router, prefix=prefix)
    app.include_router(laboratory.router, prefix=prefix)
    app.include_router(chatbot.router, prefix=prefix)

    return app


app = create_app()
