"""Primary agent — agentic tool-call loop.

This is the main reasoning agent for Level 1. It:
  1. Builds a conversation context (system prompt + history + user message)
  2. Calls the LLM via ProviderRouter
  3. If the LLM requests tool calls, executes them and feeds results back
  4. Repeats until the LLM produces a final text response OR max_iterations is hit
  5. Returns the final text to be sent back to the user via Discord
"""

from __future__ import annotations

import json
import logging
from typing import Any

from anticlaw.agents.base import Agent, AgentConfig
from anticlaw.providers.router import ProviderRouter
from anticlaw.tools.registry import ToolRegistry

log = logging.getLogger(__name__)

_DEFAULT_SYSTEM_PROMPT = """\
You are AntiClaw, a personal AI assistant accessible exclusively through Discord.
You are helpful, concise, and accurate.
When you need to know the current time or date, use the get_current_time tool.
Keep responses focused and avoid unnecessary verbosity.
"""


class PrimaryAgent(Agent):
    """Level 1 agentic loop — single-agent, tool-calling capable."""

    def __init__(
        self,
        router: ProviderRouter,
        tool_registry: ToolRegistry,
        max_iterations: int = 10,
        system_prompt: str = _DEFAULT_SYSTEM_PROMPT,
    ) -> None:
        config = AgentConfig(
            name="primary",
            role="General-purpose assistant",
            allowed_tools=list(tool_registry._tools.keys()),
            provider_preference="lmstudio",
            system_prompt=system_prompt,
        )
        super().__init__(config)
        self._router = router
        self._tool_registry = tool_registry
        self._max_iterations = max_iterations

    async def run(
        self,
        message: str,
        history: list[dict[str, Any]],
    ) -> str:
        """Run the agentic loop for a single user message.

        Args:
            message: Raw user message text.
            history: Prior turns in OpenAI message format.

        Returns:
            Agent's text reply (may be the final LLM content or a
            fallback message if all iterations are consumed).
        """
        # Build initial message list
        messages: list[dict[str, Any]] = [
            {"role": "system", "content": self.config.system_prompt},
            *history,
            {"role": "user", "content": message},
        ]

        tool_schemas = self._tool_registry.all_schemas(
            allowed=self.config.allowed_tools or None
        )

        for iteration in range(1, self._max_iterations + 1):
            log.debug("Agent loop iteration %d/%d", iteration, self._max_iterations)

            response = await self._router.complete(
                messages=messages,
                tools=tool_schemas if tool_schemas else None,
            )

            # ── No tool calls → final answer ─────────────────────────────────
            if not response.tool_calls:
                final = response.content or ""
                log.debug("Agent produced final answer after %d iteration(s)", iteration)
                return final

            # ── Process tool calls ────────────────────────────────────────────
            # Append the assistant's tool-call turn to history
            messages.append(
                {
                    "role": "assistant",
                    "content": response.content,  # may be None
                    "tool_calls": [
                        {
                            "id": tc.id,
                            "type": "function",
                            "function": {
                                "name": tc.name,
                                "arguments": json.dumps(tc.arguments),
                            },
                        }
                        for tc in response.tool_calls
                    ],
                }
            )

            # Execute each requested tool
            for tc in response.tool_calls:
                result = await self._execute_tool(tc.name, tc.arguments)
                log.debug("Tool '%s' executed — result length: %d chars", tc.name, len(result))
                messages.append(
                    {
                        "role": "tool",
                        "tool_call_id": tc.id,
                        "content": result,
                    }
                )

        # ── Safety limit hit ─────────────────────────────────────────────────
        log.warning(
            "Agent reached max_iterations (%d) without a final answer",
            self._max_iterations,
        )
        return (
            "I ran into a problem completing your request "
            f"(hit the {self._max_iterations}-step safety limit). "
            "Please try again or rephrase your question."
        )

    async def _execute_tool(self, name: str, arguments: dict[str, Any]) -> str:
        """Look up and execute a tool; return its string result."""
        try:
            tool = self._tool_registry.get(name)
        except KeyError:
            log.warning("LLM requested unknown tool '%s'", name)
            return f"Error: tool '{name}' is not available."
        try:
            return await tool.execute(**arguments)
        except Exception as exc:
            log.warning("Tool '%s' raised %s", name, type(exc).__name__)
            return f"Error running {name}: {type(exc).__name__}"
