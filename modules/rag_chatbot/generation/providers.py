"""Configurable LLM generation providers with explicit error & rate-limit handling."""

from __future__ import annotations

import re
from abc import ABC, abstractmethod
from dataclasses import dataclass

import httpx


class LLMProviderError(RuntimeError):
    """Raised when an upstream LLM API fails, times out, or is misconfigured."""


class LLMRateLimitError(LLMProviderError):
    """Raised when an upstream LLM API returns HTTP 429 rate limiting."""


@dataclass(frozen=True)
class LLMGenerationConfig:
    """Environment-driven LLM client configuration."""

    provider: str
    model_name: str
    api_key: str = ""
    base_url: str = ""
    timeout_seconds: int = 30
    max_tokens: int = 600
    temperature: float = 0.1


class LLMProvider(ABC):
    """Abstract text-generation backend for grounded RAG responses."""

    provider_name: str

    @abstractmethod
    async def generate(self, system_prompt: str, user_prompt: str) -> str:
        """Generate grounded response text from system and user prompts."""


def verify_and_clean_citations(answer: str, max_citation_id: int) -> tuple[str, list[int]]:
    """Strip out-of-range bracket citations and return valid cited IDs."""
    found_valid: list[int] = []

    def _replace(match: re.Match[str]) -> str:
        num = int(match.group(1))
        if 1 <= num <= max_citation_id:
            if num not in found_valid:
                found_valid.append(num)
            return match.group(0)
        return ""

    cleaned = re.sub(r"\[(\d+)\]", _replace, answer)
    cleaned = re.sub(r"[ \t]{2,}", " ", cleaned).strip()
    return cleaned, sorted(found_valid)


class OpenAICompatibleProvider(LLMProvider):
    """Calls any OpenAI-compatible ``/chat/completions`` endpoint via HTTPX."""

    provider_name = "openai_compatible"

    def __init__(self, config: LLMGenerationConfig) -> None:
        self._config = config
        self._endpoint = (config.base_url.rstrip("/") or "https://api.openai.com/v1") + (
            "/chat/completions"
        )

    async def generate(self, system_prompt: str, user_prompt: str) -> str:
        if not self._config.api_key or not self._config.model_name:
            raise LLMProviderError(
                "OpenAI-compatible provider requires LLM_API_KEY and LLM_MODEL_NAME."
            )

        payload = {
            "model": self._config.model_name,
            "temperature": self._config.temperature,
            "max_tokens": self._config.max_tokens,
            "messages": [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt},
            ],
        }
        headers = {
            "Authorization": f"Bearer {self._config.api_key}",
            "Content-Type": "application/json",
        }
        try:
            async with httpx.AsyncClient(timeout=self._config.timeout_seconds) as client:
                resp = await client.post(self._endpoint, json=payload, headers=headers)
        except httpx.TimeoutException as exc:
            raise LLMProviderError("LLM provider request timed out.") from exc
        except httpx.HTTPError as exc:
            raise LLMProviderError("Failed to connect to the configured LLM provider.") from exc

        if resp.status_code == 429:
            raise LLMRateLimitError("LLM provider rate limit exceeded. Please retry later.")
        if resp.status_code >= 400:
            raise LLMProviderError(f"LLM provider returned HTTP {resp.status_code}.")

        data = resp.json()
        try:
            return str(data["choices"][0]["message"]["content"]).strip()
        except (KeyError, IndexError, TypeError) as exc:
            raise LLMProviderError("Unexpected response structure from LLM provider.") from exc


class GeminiProvider(LLMProvider):
    """Calls Google Gemini ``generateContent`` REST API via HTTPX."""

    provider_name = "gemini"

    def __init__(self, config: LLMGenerationConfig) -> None:
        self._config = config

    async def generate(self, system_prompt: str, user_prompt: str) -> str:
        if not self._config.api_key or not self._config.model_name:
            raise LLMProviderError("Gemini provider requires LLM_API_KEY and LLM_MODEL_NAME.")

        base = (
            self._config.base_url.rstrip("/") or "https://generativelanguage.googleapis.com/v1beta"
        )
        url = f"{base}/models/{self._config.model_name}:generateContent"
        payload = {
            "system_instruction": {"parts": [{"text": system_prompt}]},
            "contents": [{"role": "user", "parts": [{"text": user_prompt}]}],
            "generationConfig": {
                "temperature": self._config.temperature,
                "maxOutputTokens": self._config.max_tokens,
            },
        }
        try:
            async with httpx.AsyncClient(timeout=self._config.timeout_seconds) as client:
                resp = await client.post(url, json=payload, params={"key": self._config.api_key})
        except httpx.TimeoutException as exc:
            raise LLMProviderError("Gemini API request timed out.") from exc
        except httpx.HTTPError as exc:
            raise LLMProviderError("Failed to connect to Gemini API.") from exc

        if resp.status_code == 429:
            raise LLMRateLimitError("Gemini API rate limit exceeded. Please retry later.")
        if resp.status_code >= 400:
            raise LLMProviderError(f"Gemini API returned HTTP {resp.status_code}.")

        data = resp.json()
        try:
            return str(data["candidates"][0]["content"]["parts"][0]["text"]).strip()
        except (KeyError, IndexError, TypeError) as exc:
            raise LLMProviderError("Unexpected response structure from Gemini API.") from exc


class OllamaProvider(LLMProvider):
    """Calls a local Ollama ``/api/chat`` instance."""

    provider_name = "ollama"

    def __init__(self, config: LLMGenerationConfig) -> None:
        self._config = config
        self._endpoint = (config.base_url.rstrip("/") or "http://localhost:11434") + "/api/chat"

    async def generate(self, system_prompt: str, user_prompt: str) -> str:
        if not self._config.model_name:
            raise LLMProviderError("Ollama provider requires LLM_MODEL_NAME.")

        payload = {
            "model": self._config.model_name,
            "stream": False,
            "options": {
                "temperature": self._config.temperature,
                "num_predict": self._config.max_tokens,
            },
            "messages": [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt},
            ],
        }
        try:
            async with httpx.AsyncClient(timeout=self._config.timeout_seconds) as client:
                resp = await client.post(self._endpoint, json=payload)
        except httpx.TimeoutException as exc:
            raise LLMProviderError("Local Ollama request timed out.") from exc
        except httpx.HTTPError as exc:
            raise LLMProviderError("Could not reach local Ollama server.") from exc

        if resp.status_code >= 400:
            raise LLMProviderError(f"Ollama returned HTTP {resp.status_code}.")

        data = resp.json()
        try:
            return str(data["message"]["content"]).strip()
        except (KeyError, TypeError) as exc:
            raise LLMProviderError("Unexpected response structure from Ollama.") from exc


def build_llm_provider(config: LLMGenerationConfig) -> LLMProvider | None:
    """Factory returning a configured LLM provider or ``None`` when disabled."""
    provider = config.provider.lower().strip()
    if provider == "none" or not provider:
        return None
    if provider == "openai_compatible":
        return OpenAICompatibleProvider(config)
    if provider == "gemini":
        return GeminiProvider(config)
    if provider == "ollama":
        return OllamaProvider(config)
    raise ValueError(f"Unsupported LLM provider '{config.provider}'.")
