"""OpenAI provider — cloud fallback (only used when LM Studio is unavailable)."""

from __future__ import annotations

import json
import logging
from typing import Any

from openai import AsyncOpenAI

from anticlaw.providers.base import LLMProvider, LLMResponse, ToolCall

log = logging.getLogger(__name__)


class OpenAIProvider(LLMProvider):
    """Real OpenAI API — used only as a fallback when LM Studio is down."""

    name = "openai"

    def __init__(self, api_key: str, model: str) -> None:
        self._model = model
        self._client = AsyncOpenAI(api_key=api_key)

    async def health_check(self) -> bool:
        """Check API reachability with a lightweight models list call."""
        try:
            models = await self._client.models.list()
            return bool(models.data)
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
