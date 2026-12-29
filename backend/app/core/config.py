"""Centralized environment-based configuration for MediSense AI."""

from __future__ import annotations

from functools import lru_cache
from pathlib import Path
from typing import Literal

from pydantic import Field, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Typed application settings loaded from environment variables or `.env`."""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
        case_sensitive=False,
    )

    # Application
    app_name: str = "MediSense AI API"
    app_version: str = "0.1.0"
    app_env: Literal["development", "staging", "production", "test"] = "development"
    debug: bool = False
    log_level: Literal["DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"] = "INFO"
    api_v1_prefix: str = "/api/v1"
    cors_origins: str = "http://localhost:5173,http://127.0.0.1:5173,http://localhost:3000"

    # Security & Upload Limits
    max_upload_size_mb: int = Field(default=10, ge=1, le=50)
    max_image_dimension: int = Field(default=4096, ge=256, le=12000)
    min_image_dimension: int = Field(default=64, ge=16, le=512)
    max_pdf_pages: int = Field(default=20, ge=1, le=100)

    # Module 1: Chest X-ray Analysis
    xray_model_checkpoint_path: str = ""
    xray_image_size: int = Field(default=224, ge=64, le=1024)
    xray_device: Literal["auto", "cpu", "cuda", "mps"] = "auto"
    xray_default_threshold: float = Field(default=0.5, ge=0.05, le=0.95)

    # Module 2: Laboratory Report Intelligence
    lab_ocr_engine: Literal["auto", "paddleocr", "easyocr", "pymupdf_only"] = "auto"
    lab_ocr_languages: str = "en"

    # Module 3: Bilingual Medical RAG Chatbot
    rag_faiss_index_dir: str = "knowledge_base/index"
    rag_embedding_model: str = "BAAI/bge-m3"
    rag_top_k: int = Field(default=4, ge=1, le=12)
    rag_min_similarity_score: float = Field(default=0.35, ge=0.0, le=1.0)
    rag_chunk_size: int = Field(default=600, ge=150, le=2000)
    rag_chunk_overlap: int = Field(default=100, ge=0, le=500)

    # Configurable LLM Provider
    llm_provider: Literal["none", "openai_compatible", "gemini", "ollama"] = "none"
    llm_model_name: str = ""
    llm_api_key: str = ""
    llm_base_url: str = ""
    llm_timeout_seconds: int = Field(default=30, ge=5, le=180)
    llm_max_tokens: int = Field(default=600, ge=64, le=4096)
    llm_temperature: float = Field(default=0.1, ge=0.0, le=1.0)

    @field_validator("cors_origins")
    @classmethod
    def _strip_origins(cls, value: str) -> str:
        return value.strip()

    @property
    def cors_origin_list(self) -> list[str]:
        """Parse comma-separated CORS origins into a clean list."""
        return [origin.strip() for origin in self.cors_origins.split(",") if origin.strip()]

    @property
    def max_upload_bytes(self) -> int:
        """Maximum allowed upload payload in bytes."""
        return self.max_upload_size_mb * 1024 * 1024

    @property
    def xray_checkpoint_path(self) -> Path | None:
        """Return resolved checkpoint path if configured."""
        raw = self.xray_model_checkpoint_path.strip()
        return Path(raw) if raw else None

    @property
    def rag_index_path(self) -> Path:
        """Return FAISS index directory path."""
        return Path(self.rag_faiss_index_dir)

    @property
    def lab_ocr_language_list(self) -> list[str]:
        """Parse comma-separated OCR language codes."""
        return [lang.strip() for lang in self.lab_ocr_languages.split(",") if lang.strip()]


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    """Return cached singleton settings instance."""
    return Settings()
