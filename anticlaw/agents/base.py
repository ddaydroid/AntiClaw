"""Abstract Agent base and AgentConfig dataclass.

Every agent — current and future — must implement this interface.
The structure is designed so the orchestrator can treat all agents
uniformly without knowing their internals.
"""

from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from typing import Any


@dataclass
class AgentConfig:
    """Declarative configuration for an agent instance.

    Used by the registry and orchestrator to understand each agent's
    capabilities and constraints without running it.
    """

    name: str
    """Unique name used in registry lookups and audit logs."""

    role: str
    """Human-readable description of what this agent specialises in."""

    allowed_tools: list[str] = field(default_factory=list)
    """Names of tools this agent is permitted to call (least privilege)."""

    provider_preference: str = "lmstudio"
    """Preferred LLM provider. Falls back via ProviderRouter if unavailable."""

    system_prompt: str = ""
    """System prompt injected at the top of every conversation turn."""


class Agent(ABC):
    """Abstract base for all AntiClaw agents.

    Concrete agents implement `run()` which processes a single user
    message and returns a text reply. History management, tool
    dispatching, and iteration limiting are all the agent's responsibility.
    """

    def __init__(self, config: AgentConfig) -> None:
        self.config = config

    @abstractmethod
    async def run(
        self,
        message: str,
        history: list[dict[str, Any]],
    ) -> str:
        """Process *message* (with *history* context) and return a reply.

        Args:
            message: The latest user message text.
            history: Prior conversation turns in OpenAI message-list format.

        Returns:
            The agent's text reply to send back to the user.
        """
