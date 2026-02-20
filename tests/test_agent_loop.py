"""Tests for PrimaryAgent agentic loop."""

import json
import pytest

from anticlaw.agents.primary import PrimaryAgent
from anticlaw.providers.base import LLMProvider, LLMResponse, ToolCall
from anticlaw.providers.router import ProviderRouter
from anticlaw.tools.registry import build_default_registry


class _MockProvider(LLMProvider):
    """Provider that returns a pre-defined sequence of responses."""

    name = "mock"

    def __init__(self, responses: list[LLMResponse]) -> None:
        self._responses = list(responses)
        self._idx = 0

    async def health_check(self) -> bool:
        return True

    async def complete(self, messages, tools=None, *, model=None) -> LLMResponse:
        resp = self._responses[min(self._idx, len(self._responses) - 1)]
        self._idx += 1
        return resp


def _make_agent(responses: list[LLMResponse], max_iter: int = 10) -> PrimaryAgent:
    provider = _MockProvider(responses)
    router = ProviderRouter([provider])
    registry = build_default_registry()
    return PrimaryAgent(router=router, tool_registry=registry, max_iterations=max_iter)


@pytest.mark.asyncio
async def test_agent_returns_direct_answer():
    """LLM responds directly with no tool calls."""
    agent = _make_agent([LLMResponse(content="Hello!")])
    result = await agent.run("hi", [])
    assert result == "Hello!"


@pytest.mark.asyncio
async def test_agent_executes_tool_then_returns_answer():
    """LLM requests get_current_time, agent executes it, LLM replies."""
    tool_call_response = LLMResponse(
        content=None,
        tool_calls=[
            ToolCall(id="call_1", name="get_current_time", arguments={})
        ],
        finish_reason="tool_calls",
    )
    final_response = LLMResponse(content="The current time is provided above.")
    agent = _make_agent([tool_call_response, final_response])
    result = await agent.run("what time is it?", [])
    assert "provided above" in result


@pytest.mark.asyncio
async def test_agent_handles_unknown_tool_gracefully():
    """LLM requests a tool that doesn't exist — agent replies with error string."""
    tool_call_response = LLMResponse(
        content=None,
        tool_calls=[ToolCall(id="c1", name="nonexistent_tool", arguments={})],
        finish_reason="tool_calls",
    )
    final_response = LLMResponse(content="Got the error, moving on.")
    agent = _make_agent([tool_call_response, final_response])
    result = await agent.run("do something", [])
    assert "moving on" in result


@pytest.mark.asyncio
async def test_agent_stops_at_max_iterations():
    """Agent returns safety message if tool calls never resolve."""
    # Each response is always a tool call → infinite loop guard triggers
    infinite = LLMResponse(
        content=None,
        tool_calls=[ToolCall(id="c1", name="get_current_time", arguments={})],
        finish_reason="tool_calls",
    )
    agent = _make_agent([infinite] * 20, max_iter=3)
    result = await agent.run("loop forever", [])
    assert "safety limit" in result.lower()
