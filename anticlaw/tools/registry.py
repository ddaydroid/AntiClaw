"""Tool registry — maps tool names to Tool instances."""

from __future__ import annotations

import logging
from typing import Any

from anticlaw.tools.base import Tool

log = logging.getLogger(__name__)


class ToolRegistry:
    """Central store for all registered tools.

    The registry is intentionally simple: a dict keyed on tool name.
    Per-agent permission filtering is applied by the agent itself when
    it calls `schemas_for(allowed_tools)`.
    """

    def __init__(self) -> None:
        self._tools: dict[str, Tool] = {}

    def register(self, tool: Tool) -> None:
        """Add *tool* to the registry. Raises if the name is already taken."""
        if tool.name in self._tools:
            raise ValueError(f"Tool '{tool.name}' is already registered")
        self._tools[tool.name] = tool
        log.debug("Registered tool '%s'", tool.name)

    def get(self, name: str) -> Tool:
        """Return the tool with *name*. Raises KeyError if not found."""
        return self._tools[name]

    def all_schemas(self, allowed: list[str] | None = None) -> list[dict[str, Any]]:
        """Return OpenAI-format schemas for all (or a subset of) tools.

        Args:
            allowed: If provided, only include tools whose names are in this list.
        """
        tools = (
            [t for n, t in self._tools.items() if n in allowed]
            if allowed is not None
            else list(self._tools.values())
        )
        return [t.to_openai_schema() for t in tools]

    def __len__(self) -> int:
        return len(self._tools)


def build_default_registry() -> ToolRegistry:
    """Construct and return the default tool registry for Level 1."""
    from anticlaw.tools.get_current_time import GetCurrentTimeTool

    registry = ToolRegistry()
    registry.register(GetCurrentTimeTool())
    return registry
