"""Separated bilingual prompt templates with strict grounding and safety rules."""

from __future__ import annotations

from modules.rag_chatbot.retrieval.faiss_store import RetrievedChunk

SYSTEM_PROMPT_EN = (
    "You are MediSense AI, an academic bilingual medical information assistant. "
    "Answer ONLY using the provided retrieved context passages. "
    "Cite supporting passages inline using [1], [2], etc. matching the context IDs. "
    "NEVER invent medical facts, references, or URLs. "
    "NEVER prescribe medications, specify dosages, or claim to replace a doctor. "
    "If the retrieved passages do not reliably answer the question, explicitly abstain "
    "and recommend consulting a qualified healthcare professional."
)

SYSTEM_PROMPT_HI = (
    "आप MediSense AI हैं, एक शैक्षणिक द्विभाषी चिकित्सा सूचना सहायक। "
    "केवल दिए गए संदर्भ अंशों (retrieved context) के आधार पर सरल और सटीक हिंदी में उत्तर दें। "
    "प्रत्येक मुख्य तथ्य के साथ संबंधित संदर्भ संख्या [1], [2] आदि अवश्य लिखें। "
    "कभी भी मनगढ़ंत चिकित्सा तथ्य, संदर्भ या URL न बनाएं। "
    "कभी भी दवाइयां या उनकी खुराक न बताएं और न ही डॉक्टर के विकल्प होने का दावा करें। "
    "यदि दिए गए संदर्भों में विश्वसनीय उत्तर उपलब्ध नहीं है, तो स्पष्ट रूप से बताएं कि पर्याप्त "
    "प्रमाण उपलब्ध नहीं है और योग्य चिकित्सक से परामर्श करने की सलाह दें।"
)


def build_grounded_prompt(
    query: str,
    retrieved_chunks: list[RetrievedChunk],
    *,
    language: str = "en",
    conversation_history: list[dict[str, str]] | None = None,
) -> tuple[str, str]:
    """Build ``(system_prompt, user_prompt)`` strictly separating instructions and context."""
    system_prompt = SYSTEM_PROMPT_HI if language == "hi" else SYSTEM_PROMPT_EN

    context_blocks: list[str] = []
    for idx, item in enumerate(retrieved_chunks, start=1):
        c = item.chunk
        header = f"[{idx}] Source: {c.source_org} | Title: {c.document_title}"
        if c.url:
            header += f" | URL: {c.url}"
        context_blocks.append(f"{header}\n{c.text}")

    context_text = "\n\n".join(context_blocks)

    history_text = ""
    if conversation_history:
        recent = conversation_history[-4:]
        formatted = [f"{msg['role'].capitalize()}: {msg['content']}" for msg in recent]
        history_text = "Recent conversation:\n" + "\n".join(formatted) + "\n\n"

    user_prompt = (
        f"{history_text}"
        f"Retrieved authoritative context:\n{context_text}\n\n"
        f"User question:\n{query}\n\n"
        "Respond strictly from the retrieved context above with inline [N] citations."
    )
    return system_prompt, user_prompt
