"""Unit tests for Module 3: Bilingual RAG chunking, retrieval, abstention, and citations."""

from __future__ import annotations

from pathlib import Path

import numpy as np
import pytest
from modules.rag_chatbot.chunking.chunker import chunk_document, detect_query_language
from modules.rag_chatbot.embeddings.base import EmbeddingProvider
from modules.rag_chatbot.evaluation.metrics import (
    citation_validity_rate,
    lexical_context_overlap,
    mean_reciprocal_rank,
    precision_at_k,
    recall_at_k,
)
from modules.rag_chatbot.generation.providers import (
    LLMProvider,
    LLMProviderError,
    verify_and_clean_citations,
)
from modules.rag_chatbot.ingestion.loader import KnowledgeDocument
from modules.rag_chatbot.prompts.medical_qa import build_grounded_prompt
from modules.rag_chatbot.retrieval.faiss_store import VectorIndexStore
from modules.rag_chatbot.service import MedicalRAGService


class _FakeEmbeddings(EmbeddingProvider):
    """Deterministic bag-of-keywords embedder strictly for unit tests."""

    model_name = "test-fake-embedder"

    def is_available(self) -> bool:
        return True

    def embed_texts(self, texts: list[str]) -> np.ndarray:
        keywords = ["hemoglobin", "anemia", "glucose", "diabetes", "एनीमिया", "हीमोग्लोबिन"]
        rows = []
        for text in texts:
            lower = text.lower()
            vec = [float(lower.count(kw)) for kw in keywords]
            rows.append(vec)
        return np.asarray(rows, dtype=np.float32)


class _StubLLM(LLMProvider):
    provider_name = "stub-test"

    def __init__(self, reply: str | None = None, fail: Exception | None = None) -> None:
        self._reply = reply
        self._fail = fail

    async def generate(self, system_prompt: str, user_prompt: str) -> str:
        if self._fail is not None:
            raise self._fail
        return self._reply or ""


def test_language_detection_english_and_hindi() -> None:
    assert detect_query_language("What causes low hemoglobin?") == "en"
    assert detect_query_language("कम हीमोग्लोबिन के सामान्य लक्षण क्या हैं?") == "hi"


def test_chunk_document_preserves_metadata_and_devanagari() -> None:
    doc = KnowledgeDocument(
        doc_id="who_anemia_hi",
        content=(
            "एनीमिया एक ऐसी स्थिति है जिसमें लाल रक्त कोशिकाओं की संख्या कम हो जाती है। "
            "इससे थकान और कमजोरी हो सकती है। "
            "सटीक जांच के लिए चिकित्सक से परामर्श करना आवश्यक है।"
        ),
        source_org="WHO",
        document_title="Anaemia Fact Sheet (Hindi)",
        url="https://www.who.int/news-room/fact-sheets",
        language="hi",
    )
    chunks = chunk_document(doc, chunk_size=100, chunk_overlap=20)
    assert len(chunks) >= 2
    assert all(c.source_org == "WHO" and c.language == "hi" and c.url for c in chunks)


def test_vector_store_build_load_and_language_filter(tmp_path: Path) -> None:
    embedder = _FakeEmbeddings()
    en_doc = KnowledgeDocument(
        doc_id="en_hb",
        content="Low hemoglobin may indicate anemia and requires clinical evaluation.",
        source_org="MedlinePlus",
        document_title="Hemoglobin Test",
        url="https://medlineplus.gov/lab-tests/",
        language="en",
    )
    hi_doc = KnowledgeDocument(
        doc_id="hi_hb",
        content="हीमोग्लोबिन कम होने पर एनीमिया की संभावना की जांच चिकित्सक द्वारा की जाती है।",
        source_org="WHO",
        document_title="Anaemia Overview",
        url="https://www.who.int/news-room/fact-sheets",
        language="hi",
    )
    chunks = chunk_document(en_doc) + chunk_document(hi_doc)
    vecs = embedder.embed_texts([c.text for c in chunks])

    store = VectorIndexStore(tmp_path / "idx")
    store.build_and_save(chunks, vecs)
    assert store.is_built

    reloaded = VectorIndexStore(tmp_path / "idx")
    reloaded.load()

    en_hits = reloaded.search(
        embedder.embed_texts(["hemoglobin anemia"])[0],
        top_k=2,
        min_score=0.5,
        language_filter="en",
    )
    assert len(en_hits) == 1
    assert en_hits[0].chunk.language == "en"


def test_verify_and_clean_citations_strips_hallucinated_ids() -> None:
    cleaned, valid = verify_and_clean_citations(
        "Low hemoglobin is linked to anemia [1]. See also [9] and [2].",
        max_citation_id=2,
    )
    assert "[9]" not in cleaned
    assert valid == [1, 2]


@pytest.mark.asyncio
async def test_rag_service_answers_with_citations_and_abstains(tmp_path: Path) -> None:
    embedder = _FakeEmbeddings()
    doc = KnowledgeDocument(
        doc_id="med_hb",
        content="Hemoglobin carries oxygen; low hemoglobin may indicate anemia.",
        source_org="MedlinePlus",
        document_title="Hemoglobin Test",
        url="https://medlineplus.gov/lab-tests/",
        language="en",
    )
    chunks = chunk_document(doc)
    index_dir = tmp_path / "rag_idx"
    VectorIndexStore(index_dir).build_and_save(
        chunks, embedder.embed_texts([c.text for c in chunks])
    )

    svc = MedicalRAGService(
        index_dir,
        embedder,
        _StubLLM(reply="Low hemoglobin may indicate anemia [1]. Consult a clinician [99]."),
        min_similarity_score=0.4,
    )

    answered = await svc.answer_query("What does low hemoglobin mean?")
    assert answered.status == "answered"
    assert answered.grounded is True
    assert answered.abstained is False
    assert "[99]" not in answered.answer
    assert len(answered.citations) == 1

    abstained = await svc.answer_query("What is the weather on Mars tomorrow?")
    assert abstained.status == "abstained"
    assert abstained.abstained is True
    assert abstained.abstention_reason == "insufficient_supporting_evidence"


@pytest.mark.asyncio
async def test_rag_service_propagates_llm_failure(tmp_path: Path) -> None:
    embedder = _FakeEmbeddings()
    doc = KnowledgeDocument(
        doc_id="med_glu",
        content="Blood glucose testing helps screen for diabetes.",
        source_org="NHS",
        document_title="Glucose",
        url="https://www.nhs.uk/conditions/",
        language="en",
    )
    chunks = chunk_document(doc)
    index_dir = tmp_path / "rag_fail_idx"
    VectorIndexStore(index_dir).build_and_save(
        chunks, embedder.embed_texts([c.text for c in chunks])
    )

    svc = MedicalRAGService(
        index_dir,
        embedder,
        _StubLLM(fail=LLMProviderError("Provider timeout")),
        min_similarity_score=0.3,
    )
    with pytest.raises(LLMProviderError, match="timeout"):
        await svc.answer_query("glucose diabetes test")


def test_build_grounded_prompt_hindi_and_retrieval_metrics() -> None:
    embedder = _FakeEmbeddings()
    doc = KnowledgeDocument(
        doc_id="d1",
        content="हीमोग्लोबिन की कमी से एनीमिया हो सकता है।",
        source_org="ICMR",
        document_title="ICMR Guidance",
        url="https://www.icmr.gov.in/",
        language="hi",
    )
    chunks = chunk_document(doc)
    store = VectorIndexStore(Path("unused"))
    store._chunks = chunks
    store._vectors = embedder.embed_texts([c.text for c in chunks])
    retrieved = store.search(embedder.embed_texts(["एनीमिया"])[0], top_k=1)

    sys_p, usr_p = build_grounded_prompt("एनीमिया क्या है?", retrieved, language="hi")
    assert "MediSense AI" in sys_p
    assert "[1] Source: ICMR" in usr_p

    assert precision_at_k(["a", "b", "c"], {"a", "c"}, 2) == 0.5
    assert recall_at_k(["a", "b", "c"], {"a", "c"}, 2) == 0.5
    assert mean_reciprocal_rank(["x", "a", "c"], {"a"}) == 0.5
    assert citation_validity_rate([1, 2, 5], 2) == pytest.approx(2 / 3, rel=1e-4)
    assert (
        lexical_context_overlap("low hemoglobin anemia", ["low hemoglobin indicates anemia"]) > 0.8
    )
