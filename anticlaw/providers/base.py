"""Abstract base class for all LLM providers."""

from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from typing import Any


@dataclass
class ToolCall:
    """A single tool invocation requested by the LLM."""

    id: str
    name: str
    arguments: dict[str, Any]


@dataclass
class LLMResponse:
    """Normalised response returned by every provider."""

    content: str | None
    """Text content of the assistant turn (may be None when tool calls are present)."""

    tool_calls: list[ToolCall] = field(default_factory=list)
    """Tool calls requested by the model (may be empty)."""

    finish_reason: str = "stop"
    """Why generation stopped: 'stop', 'tool_calls', 'length', etc."""


class LLMProvider(ABC):
    """Unified interface for any LLM backend.

    All provider implementations must be async-safe and must never
    log message content or API secrets.
    """

    #: Human-readable name used in logs (no secrets).
    name: str

    @abstractmethod
    async def health_check(self) -> bool:
        """Return True if the provider is reachable and ready.

        Must complete within a reasonable timeout (≤5 s).
        Must not raise — return False on any error.
        """

    @abstractmethod
    async def complete(
        self,
        messages: list[dict[str, Any]],
        tools: list[dict[str, Any]] | None = None,
        *,
        model: str | None = None,
    ) -> LLMResponse:
        """Send *messages* to the LLM and return a normalised response.

        Args:
            messages: OpenAI-format message list.
            tools: Optional list of OpenAI-format tool schemas.
            model: Override the configured model for this call.

        Raises:
            Exception: Any provider-level error — the router will catch these.
        """
