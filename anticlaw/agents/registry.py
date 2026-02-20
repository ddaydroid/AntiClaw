"""Agent registry — maps agent names to Agent instances.

This registry is the hook point for multi-agent expansion in Level N.
The orchestrator will look up specialists here and route tasks to them.
"""

from __future__ import annotations

import logging

from anticlaw.agents.base import Agent

log = logging.getLogger(__name__)


class AgentRegistry:
    """Thread-safe (GIL-protected) name → Agent store."""

    def __init__(self) -> None:
        self._agents: dict[str, Agent] = {}

    def register(self, agent: Agent) -> None:
        if agent.config.name in self._agents:
            raise ValueError(f"Agent '{agent.config.name}' is already registered")
        self._agents[agent.config.name] = agent
        log.debug("Registered agent '%s' (role: %s)", agent.config.name, agent.config.role)

    def get(self, name: str) -> Agent:
        return self._agents[name]

    def list_names(self) -> list[str]:
        return list(self._agents.keys())

    def __len__(self) -> int:
        return len(self._agents)
