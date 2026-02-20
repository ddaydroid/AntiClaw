"""Memory interface — abstract read/write API across all agents.

This interface is the contract that Level 2 (SQLite) will implement.
All agents must go through this interface — never write to storage directly.

Design goals:
  - Consistent API for single-agent (Level 1) and multi-agent (Level N)
  - Audit-friendly: every write records *which agent* wrote it
  - Swappable: in-memory stub now, SQLite in Level 2, remote in Level N
"""

from __future__ import annotations

from abc import ABC, abstractmethod


class MemoryInterface(ABC):
    """Shared memory API used by all agents.

    Agents identify themselves via the `agent` parameter so audit
    trails can be reconstructed (who said what, when, and why).
    """

    @abstractmethod
    async def store(self, key: str, value: str, *, agent: str) -> None:
        """Write an arbitrary key-value pair attributed to *agent*."""

    @abstractmethod
    async def retrieve(self, key: str) -> str | None:
        """Read a stored value by *key*. Returns None if not found."""

    @abstractmethod
    async def append_turn(
        self,
        session_id: str,
        role: str,
        content: str,
        *,
        agent: str,
    ) -> None:
        """Append a conversation turn to *session_id*'s history.

        Args:
            session_id: Unique identifier for the conversation (e.g., Discord channel ID).
            role: OpenAI role string: 'user', 'assistant', or 'tool'.
            content: Turn text content.
            agent: Name of the agent authoring this turn.
        """

    @abstractmethod
    async def get_history(self, session_id: str) -> list[dict[str, str]]:
        """Return all turns for *session_id* in OpenAI message-list format."""


class InMemoryMemory(MemoryInterface):
    """Ephemeral in-memory implementation used during Level 1.

    Data is lost on restart. Replaced by SQLiteMemory in Level 2.
    """

    def __init__(self) -> None:
        self._kv: dict[str, str] = {}
        self._history: dict[str, list[dict[str, str]]] = {}

    async def store(self, key: str, value: str, *, agent: str) -> None:  # noqa: ARG002
        self._kv[key] = value

    async def retrieve(self, key: str) -> str | None:
        return self._kv.get(key)

    async def append_turn(
        self,
        session_id: str,
        role: str,
        content: str,
        *,
        agent: str,  # noqa: ARG002
    ) -> None:
        self._history.setdefault(session_id, []).append(
            {"role": role, "content": content}
        )

    async def get_history(self, session_id: str) -> list[dict[str, str]]:
        return list(self._history.get(session_id, []))
