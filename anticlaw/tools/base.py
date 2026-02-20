"""Abstract Tool base class."""

from __future__ import annotations

from abc import ABC, abstractmethod
from typing import Any


class Tool(ABC):
    """Base class for all agent tools.

    Each tool exposes a JSON-Schema-described interface so the LLM can
    decide when and how to call it. All tools must be async and must
    return a plain string result (which is fed back to the LLM as the
    tool result message).
    """

    #: Machine-readable name (must be unique in the registry).
    name: str

    #: Human-readable description fed to the LLM in the tool schema.
    description: str

    #: JSON Schema for the tool's input parameters.
    parameters: dict[str, Any]

    @abstractmethod
    async def execute(self, **kwargs: Any) -> str:
        """Execute the tool and return a string result.

        The result is injected back into the LLM conversation as a
        ``tool`` role message. Keep it concise and factual.
        """

    def to_openai_schema(self) -> dict[str, Any]:
        """Return the OpenAI-format function tool descriptor."""
        return {
            "type": "function",
            "function": {
                "name": self.name,
                "description": self.description,
                "parameters": self.parameters,
            },
        }
