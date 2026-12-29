"""Centralized FastAPI dependency container avoiding circular imports."""

from __future__ import annotations

from dataclasses import dataclass

from fastapi import Request

from backend.app.core.config import Settings
from backend.app.services.chatbot_service import ChatbotService
from backend.app.services.laboratory_service import LaboratoryService
from backend.app.services.xray_service import XrayService


@dataclass
class ServiceContainer:
    """Holds instantiated module services bound to application lifespan."""

    settings: Settings
    xray: XrayService
    laboratory: LaboratoryService
    chatbot: ChatbotService


def build_container(settings: Settings) -> ServiceContainer:
    """Construct all backend services from centralized settings."""
    return ServiceContainer(
        settings=settings,
        xray=XrayService(settings),
        laboratory=LaboratoryService(settings),
        chatbot=ChatbotService(settings),
    )


def get_container(request: Request) -> ServiceContainer:
    """FastAPI dependency returning the app-scoped ServiceContainer."""
    return request.app.state.services
