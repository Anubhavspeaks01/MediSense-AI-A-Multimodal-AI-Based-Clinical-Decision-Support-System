"""Thin service wrapper exposing Module 3 (Bilingual Medical RAG Chatbot)."""

from __future__ import annotations

from modules.rag_chatbot.embeddings.sentence_transformer import SentenceTransformerEmbeddings
from modules.rag_chatbot.generation.providers import (
    LLMGenerationConfig,
    LLMProviderError,
    LLMRateLimitError,
    build_llm_provider,
)
from modules.rag_chatbot.service import MedicalRAGService

from backend.app.core.config import Settings
from backend.app.core.exceptions import ExternalProviderError, RateLimitError
from backend.app.schemas.chatbot import (
    ChatbotQueryRequest,
    ChatbotQueryResponse,
    SourceCitation,
)
from backend.app.schemas.common import MEDICAL_DISCLAIMER
from backend.app.schemas.system import ModuleStatus


class ChatbotService:
    """Dependency-injected service managing retrieval and grounded generation."""

    def __init__(self, settings: Settings) -> None:
        embeddings = SentenceTransformerEmbeddings(model_name=settings.rag_embedding_model)
        llm_config = LLMGenerationConfig(
            provider=settings.llm_provider,
            model_name=settings.llm_model_name,
            api_key=settings.llm_api_key,
            base_url=settings.llm_base_url,
            timeout_seconds=settings.llm_timeout_seconds,
            max_tokens=settings.llm_max_tokens,
            temperature=settings.llm_temperature,
        )
        llm_provider = build_llm_provider(llm_config)
        self._rag = MedicalRAGService(
            settings.rag_index_path,
            embeddings,
            llm_provider,
            top_k=settings.rag_top_k,
            min_similarity_score=settings.rag_min_similarity_score,
        )

    def get_status(self) -> ModuleStatus:
        status, capabilities, missing = self._rag.status_snapshot()
        summaries = {
            "ready": "Vector index, multilingual embeddings, and LLM provider are configured.",
            "partial": "Retrieval index ready; configure an LLM provider for synthesized answers.",
            "not_configured": (
                "RAG pipeline scaffold ready; embeddings or FAISS vector index not configured yet."
            ),
        }
        return ModuleStatus(
            name="Bilingual Medical RAG Chatbot",
            status=status,  # type: ignore[arg-type]
            summary=summaries[status],
            capabilities=capabilities,
            missing_requirements=missing,
        )

    async def answer(self, request: ChatbotQueryRequest) -> ChatbotQueryResponse:
        history = [msg.model_dump() for msg in request.conversation_history]
        try:
            result = await self._rag.answer_query(
                request.query,
                language=request.language,
                top_k=request.top_k,
                conversation_history=history,
            )
        except LLMRateLimitError as exc:
            raise RateLimitError(str(exc)) from exc
        except LLMProviderError as exc:
            raise ExternalProviderError(str(exc)) from exc

        return ChatbotQueryResponse(
            status=result.status,  # type: ignore[arg-type]
            answer=result.answer,
            detected_language=result.detected_language,  # type: ignore[arg-type]
            grounded=result.grounded,
            abstained=result.abstained,
            abstention_reason=result.abstention_reason,
            llm_provider_used=result.llm_provider_used,
            citations=[
                SourceCitation(
                    citation_id=c.citation_id,
                    source_org=c.source_org,
                    document_title=c.document_title,
                    url=c.url,
                    language=c.language,
                    section=c.section,
                    similarity_score=c.similarity_score,
                    excerpt=c.excerpt,
                )
                for c in result.citations
            ],
            setup_instructions=result.setup_instructions,
            warnings=result.warnings,
            disclaimer=MEDICAL_DISCLAIMER,
        )
