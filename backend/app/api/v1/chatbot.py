"""Bilingual medical RAG chatbot REST API router."""

from __future__ import annotations

from fastapi import APIRouter, Depends

from backend.app.schemas.chatbot import ChatbotQueryRequest, ChatbotQueryResponse
from backend.app.services.container import ServiceContainer, get_container

router = APIRouter(prefix="/chatbot", tags=["Bilingual Medical RAG Chatbot"])


@router.post(
    "/query",
    response_model=ChatbotQueryResponse,
    summary="Submit a Hindi or English query to the grounded medical RAG assistant",
)
async def query_chatbot(
    payload: ChatbotQueryRequest,
    container: ServiceContainer = Depends(get_container),
) -> ChatbotQueryResponse:
    """Delegate query retrieval, abstention, and grounded generation to ChatbotService."""
    return await container.chatbot.answer(payload)
