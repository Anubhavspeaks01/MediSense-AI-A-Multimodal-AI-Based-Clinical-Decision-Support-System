"""End-to-end bilingual medical RAG orchestration service."""

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path

from modules.rag_chatbot.chunking.chunker import detect_query_language
from modules.rag_chatbot.embeddings.base import EmbeddingProvider
from modules.rag_chatbot.generation.providers import (
    LLMProvider,
    verify_and_clean_citations,
)
from modules.rag_chatbot.prompts.medical_qa import build_grounded_prompt
from modules.rag_chatbot.retrieval.faiss_store import (
    RetrievedChunk,
    VectorIndexStore,
    is_faiss_available,
)


@dataclass(frozen=True)
class RAGCitation:
    citation_id: int
    source_org: str
    document_title: str
    url: str | None
    language: str
    section: str | None
    similarity_score: float
    excerpt: str


@dataclass(frozen=True)
class RAGQueryResult:
    status: str  # "answered" | "abstained" | "not_configured" | "retrieval_only"
    answer: str
    detected_language: str
    grounded: bool
    abstained: bool
    abstention_reason: str | None = None
    llm_provider_used: str | None = None
    citations: list[RAGCitation] = field(default_factory=list)
    setup_instructions: list[str] = field(default_factory=list)
    warnings: list[str] = field(default_factory=list)


_ABSTAIN_EN = (
    "I do not have sufficiently relevant information from the curated medical knowledge base "
    "to answer this question reliably. Please consult a qualified healthcare professional."
)
_ABSTAIN_HI = (
    "इस प्रश्न का विश्वसनीय उत्तर देने के लिए हमारे सत्यापित चिकित्सा ज्ञानकोष में पर्याप्त प्रासंगिक "
    "जानकारी उपलब्ध नहीं है। कृपया किसी योग्य चिकित्सक से परामर्श करें।"
)


class MedicalRAGService:
    """Grounded bilingual retrieval-augmented medical Q&A pipeline."""

    def __init__(
        self,
        index_dir: Path,
        embedding_provider: EmbeddingProvider,
        llm_provider: LLMProvider | None = None,
        *,
        top_k: int = 4,
        min_similarity_score: float = 0.35,
    ) -> None:
        self._store = VectorIndexStore(index_dir)
        self._embeddings = embedding_provider
        self._llm = llm_provider
        self._top_k = top_k
        self._min_score = min_similarity_score
        self._loaded = False

    def _missing_requirements(self) -> list[str]:
        missing: list[str] = []
        if not self._embeddings.is_available():
            missing.append(
                "Embedding dependency `sentence-transformers` is not installed "
                "(`pip install -r requirements-ml.txt`)."
            )
        if not self._store.is_built:
            missing.append(
                f"Vector index not built at '{self._store.index_dir}'. "
                "Run `python scripts/build_rag_index.py`."
            )
        return missing

    def status_snapshot(self) -> tuple[str, dict[str, bool], list[str]]:
        """Report readiness of retrieval and generation independently."""
        missing = self._missing_requirements()
        llm_ready = self._llm is not None
        if not llm_ready:
            missing.append(
                "No LLM provider configured (set `LLM_PROVIDER`, `LLM_MODEL_NAME`, "
                "and `LLM_API_KEY` if required)."
            )

        capabilities = {
            "chunking_and_language_detection": True,
            "faiss_installed": is_faiss_available(),
            "embeddings_installed": self._embeddings.is_available(),
            "vector_index_built": self._store.is_built,
            "llm_provider_configured": llm_ready,
        }
        if not self._embeddings.is_available() or not self._store.is_built:
            status = "not_configured"
        elif not llm_ready:
            status = "partial"
        else:
            status = "ready"
        return status, capabilities, missing

    def _ensure_loaded(self) -> None:
        if not self._loaded:
            self._store.load()
            self._loaded = True

    def _to_citations(self, chunks: list[RetrievedChunk]) -> list[RAGCitation]:
        return [
            RAGCitation(
                citation_id=idx,
                source_org=item.chunk.source_org,
                document_title=item.chunk.document_title,
                url=item.chunk.url,
                language=item.chunk.language,
                section=item.chunk.section,
                similarity_score=item.similarity_score,
                excerpt=item.chunk.text[:320] + ("..." if len(item.chunk.text) > 320 else ""),
            )
            for idx, item in enumerate(chunks, start=1)
        ]

    async def answer_query(
        self,
        query: str,
        *,
        language: str = "auto",
        top_k: int | None = None,
        conversation_history: list[dict[str, str]] | None = None,
    ) -> RAGQueryResult:
        """Retrieve relevant sources and generate a strictly grounded citation-backed reply."""
        resolved_lang = detect_query_language(query) if language == "auto" else language

        if not self._embeddings.is_available() or not self._store.is_built:
            missing = self._missing_requirements()
            msg = (
                "Medical RAG knowledge index is not configured yet. MediSense AI does not "
                "invent medical facts or references."
                if resolved_lang == "en"
                else "मेडिकल RAG ज्ञानकोष अभी कॉन्फ़िगर नहीं किया गया है। MediSense AI मनगढ़ंत "
                "चिकित्सा जानकारी या संदर्भ उत्पन्न नहीं करता।"
            )
            return RAGQueryResult(
                status="not_configured",
                answer=msg,
                detected_language=resolved_lang,
                grounded=False,
                abstained=True,
                abstention_reason="knowledge_index_not_configured",
                setup_instructions=[
                    "1. Place licensed WHO/MedlinePlus/NHS/ICMR docs in knowledge_base/documents/",
                    "2. Install ML dependencies: pip install -r requirements-ml.txt",
                    "3. Build the vector index: python scripts/build_rag_index.py",
                    "4. Configure LLM_PROVIDER, LLM_MODEL_NAME, and credentials in .env",
                ]
                + [f"Prerequisite: {item}" for item in missing],
            )

        self._ensure_loaded()
        query_vec = self._embeddings.embed_texts([query])[0]
        k = top_k or self._top_k
        retrieved = self._store.search(
            query_vec,
            top_k=k,
            min_score=self._min_score,
        )

        if not retrieved:
            return RAGQueryResult(
                status="abstained",
                answer=_ABSTAIN_HI if resolved_lang == "hi" else _ABSTAIN_EN,
                detected_language=resolved_lang,
                grounded=True,
                abstained=True,
                abstention_reason="insufficient_supporting_evidence",
            )

        citations = self._to_citations(retrieved)

        if self._llm is None:
            intro = (
                "LLM generation is not configured (`LLM_PROVIDER=none`). Showing the most "
                "relevant retrieved source excerpts directly:"
                if resolved_lang == "en"
                else "LLM उत्तर निर्माण कॉन्फ़िगर नहीं है (`LLM_PROVIDER=none`)। नीचे सबसे प्रासंगिक "
                "सत्यापित संदर्भ अंश सीधे दिखाए गए हैं:"
            )
            return RAGQueryResult(
                status="retrieval_only",
                answer=intro,
                detected_language=resolved_lang,
                grounded=True,
                abstained=False,
                citations=citations,
                warnings=[
                    "Configure LLM_PROVIDER in .env to enable synthesized bilingual answers."
                ],
            )

        system_prompt, user_prompt = build_grounded_prompt(
            query,
            retrieved,
            language=resolved_lang,
            conversation_history=conversation_history,
        )
        raw_answer = await self._llm.generate(system_prompt, user_prompt)
        cleaned_answer, valid_ids = verify_and_clean_citations(raw_answer, len(citations))

        warnings: list[str] = []
        if not valid_ids:
            warnings.append(
                "Generated answer did not include verifiable inline citation markers; "
                "review the retrieved source excerpts carefully."
            )

        return RAGQueryResult(
            status="answered",
            answer=cleaned_answer,
            detected_language=resolved_lang,
            grounded=bool(valid_ids),
            abstained=False,
            llm_provider_used=self._llm.provider_name,
            citations=citations,
            warnings=warnings,
        )
