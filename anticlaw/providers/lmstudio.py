"""LM Studio provider — local OpenAI-compatible API (primary)."""

from __future__ import annotations

import json
import logging
from typing import Any

import httpx
from openai import AsyncOpenAI

from anticlaw.providers.base import LLMProvider, LLMResponse, ToolCall

log = logging.getLogger(__name__)


class LMStudioProvider(LLMProvider):
    """Communicates with LM Studio's OpenAI-compatible local server.

    Uses the official OpenAI SDK with a custom base_url so the exact same
    code works for both LM Studio and the real OpenAI API.
    """

    name = "lmstudio"

    def __init__(self, base_url: str, model: str) -> None:
        self._base_url = base_url
        self._model = model
        self._client = AsyncOpenAI(
            base_url=base_url,
            api_key="lm-studio",  # LM Studio ignores the key value
        )

    async def health_check(self) -> bool:
        """GET /v1/models — returns True if at least one model is listed."""
        try:
            async with httpx.AsyncClient(timeout=3.0) as http:
                r = await http.get(f"{self._base_url}/models")
            if r.status_code == 200:
                data = r.json()
                return bool(data.get("data"))
            return False
        except Exception:
            return False

    async def complete(
        self,
        messages: list[dict[str, Any]],
        tools: list[dict[str, Any]] | None = None,
        *,
        model: str | None = None,
    ) -> LLMResponse:
        kwargs: dict[str, Any] = {
            "model": model or self._model,
            "messages": messages,
        }
        if tools:
            kwargs["tools"] = tools
            kwargs["tool_choice"] = "auto"

        response = await self._client.chat.completions.create(**kwargs)
        choice = response.choices[0]
        msg = choice.message

        tool_calls: list[ToolCall] = []
        if msg.tool_calls:
            for tc in msg.tool_calls:
                try:
                    args = json.loads(tc.function.arguments)
                except json.JSONDecodeError:
                    args = {}
                tool_calls.append(
                    ToolCall(id=tc.id, name=tc.function.name, arguments=args)
                )

        return LLMResponse(
            content=msg.content,
            tool_calls=tool_calls,
            finish_reason=choice.finish_reason or "stop",
        )
