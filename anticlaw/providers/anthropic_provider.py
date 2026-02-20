"""Anthropic provider — secondary cloud fallback."""

from __future__ import annotations

import logging
from typing import Any

from anthropic import AsyncAnthropic

from anticlaw.providers.base import LLMProvider, LLMResponse, ToolCall

log = logging.getLogger(__name__)

# Anthropic uses a different tool schema shape; we translate from OpenAI format.
_MAX_TOKENS = 4096


def _openai_tools_to_anthropic(
    tools: list[dict[str, Any]],
) -> list[dict[str, Any]]:
    """Convert OpenAI-format tool schemas to Anthropic's format."""
    result = []
    for t in tools:
        fn = t.get("function", {})
        result.append(
            {
                "name": fn.get("name", ""),
                "description": fn.get("description", ""),
                "input_schema": fn.get("parameters", {"type": "object", "properties": {}}),
            }
        )
    return result


def _openai_messages_to_anthropic(
    messages: list[dict[str, Any]],
) -> tuple[str | None, list[dict[str, Any]]]:
    """Split out the system prompt and convert message roles.

    Anthropic separates the system prompt from the messages list and
    uses 'user'/'assistant' roles only (no 'tool' role — tool results
    are embedded as content blocks).
    """
    system: str | None = None
    anthropic_messages: list[dict[str, Any]] = []

    for msg in messages:
        role = msg.get("role")
        content = msg.get("content", "")

        if role == "system":
            system = content
        elif role in ("user", "assistant"):
            anthropic_messages.append({"role": role, "content": content or ""})
        elif role == "tool":
            # Tool results injected as a user turn in Anthropic's API
            anthropic_messages.append(
                {
                    "role": "user",
                    "content": [
                        {
                            "type": "tool_result",
                            "tool_use_id": msg.get("tool_call_id", ""),
                            "content": str(content),
                        }
                    ],
                }
            )

    return system, anthropic_messages


class AnthropicProvider(LLMProvider):
    """Anthropic Claude — last-resort fallback when both LM Studio and OpenAI are down."""

    name = "anthropic"

    def __init__(self, api_key: str, model: str) -> None:
        self._model = model
        self._client = AsyncAnthropic(api_key=api_key) if api_key else None

    async def health_check(self) -> bool:
        if not self._client:
            return False
        try:
            # Cheapest possible call to verify the key is valid
            await self._client.models.list()
            return True
        except Exception:
            return False

    async def complete(
        self,
        messages: list[dict[str, Any]],
        tools: list[dict[str, Any]] | None = None,
        *,
        model: str | None = None,
    ) -> LLMResponse:
        if not self._client:
            raise RuntimeError("Anthropic API key not configured")

        system, anthropic_messages = _openai_messages_to_anthropic(messages)

        kwargs: dict[str, Any] = {
            "model": model or self._model,
            "max_tokens": _MAX_TOKENS,
            "messages": anthropic_messages,
        }
        if system:
            kwargs["system"] = system
        if tools:
            kwargs["tools"] = _openai_tools_to_anthropic(tools)

        response = await self._client.messages.create(**kwargs)

        tool_calls: list[ToolCall] = []
        text_content: str | None = None

        for block in response.content:
            if block.type == "text":
                text_content = block.text
            elif block.type == "tool_use":
                tool_calls.append(
                    ToolCall(
                        id=block.id,
                        name=block.name,
                        arguments=block.input if isinstance(block.input, dict) else {},
                    )
                )

        finish_reason = "stop"
        if response.stop_reason == "tool_use":
            finish_reason = "tool_calls"
        elif response.stop_reason == "max_tokens":
            finish_reason = "length"

        return LLMResponse(
            content=text_content,
            tool_calls=tool_calls,
            finish_reason=finish_reason,
        )
