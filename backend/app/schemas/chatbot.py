"""Pydantic schemas for Module 3: Bilingual Medical RAG Chatbot."""

from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, Field

LanguageCode = Literal["auto", "en", "hi"]


class ChatMessage(BaseModel):
    """Single message from active session conversation history."""

    role: Literal["user", "assistant"]
    content: str = Field(..., min_length=1, max_length=2000)


class ChatbotQueryRequest(BaseModel):
    """Validated query payload for ``POST /api/v1/chatbot/query``."""

    query: str = Field(..., min_length=2, max_length=1500)
    language: LanguageCode = "auto"
    top_k: int | None = Field(default=None, ge=1, le=12)
    conversation_history: list[ChatMessage] = Field(default_factory=list, max_length=12)


class SourceCitation(BaseModel):
    """Verified citation referencing a retrieved authoritative knowledge chunk."""

    citation_id: int
    source_org: str
    document_title: str
    url: str | None = None
    language: str
    section: str | None = None
    similarity_score: float = Field(..., ge=0.0, le=1.0)
    excerpt: str


class ChatbotQueryResponse(BaseModel):
    """Structured response returned by ``POST /api/v1/chatbot/query``."""

    status: Literal["answered", "abstained", "not_configured", "retrieval_only"]
    answer: str
    detected_language: Literal["en", "hi"]
    grounded: bool
    abstained: bool
    abstention_reason: str | None = None
    llm_provider_used: str | None = None
    citations: list[SourceCitation] = Field(default_factory=list)
    setup_instructions: list[str] = Field(default_factory=list)
    warnings: list[str] = Field(default_factory=list)
    disclaimer: str
