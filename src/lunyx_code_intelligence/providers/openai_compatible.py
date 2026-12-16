"""Minimal client for OpenAI-compatible chat-completions endpoints."""

from __future__ import annotations

import json
import urllib.error
import urllib.request

from ..models import ChatMessage, ModelReply


class ProviderError(RuntimeError):
    """Raised when an inference provider cannot return a valid response."""


class OpenAICompatibleProvider:
    def __init__(self, base_url: str, model: str, timeout_seconds: int = 120) -> None:
        self.base_url = base_url.rstrip("/")
        self.model = model
        self.timeout_seconds = timeout_seconds

    def chat(self, messages: list[ChatMessage]) -> ModelReply:
        endpoint = f"{self.base_url}/chat/completions"
        payload = {
            "model": self.model,
            "messages": [{"role": item.role, "content": item.content} for item in messages],
            "temperature": 0.2,
        }
        request = urllib.request.Request(
            endpoint,
            data=json.dumps(payload).encode("utf-8"),
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        try:
            with urllib.request.urlopen(request, timeout=self.timeout_seconds) as response:
                data = json.loads(response.read().decode("utf-8"))
        except (urllib.error.URLError, TimeoutError, json.JSONDecodeError) as exc:
            raise ProviderError(f"Inference request failed: {exc}") from exc

        try:
            content = data["choices"][0]["message"]["content"]
        except (KeyError, IndexError, TypeError) as exc:
            message = "Provider response did not contain choices[0].message.content"
            raise ProviderError(message) from exc
        if not isinstance(content, str) or not content.strip():
            raise ProviderError("Provider returned an empty assistant response")
        return ModelReply(content=content, model=str(data.get("model", self.model)))
