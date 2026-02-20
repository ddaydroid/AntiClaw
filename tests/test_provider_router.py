"""Tests for ProviderRouter fallback logic."""

import pytest

from anticlaw.providers.base import LLMProvider, LLMResponse
from anticlaw.providers.router import ProviderRouter


class _MockProvider(LLMProvider):
    """Configurable mock provider for testing."""

    def __init__(self, name: str, healthy: bool, response: LLMResponse | None = None):
        self.name = name
        self._healthy = healthy
        self._response = response or LLMResponse(content="mock response")
        self.call_count = 0

    async def health_check(self) -> bool:
        return self._healthy

    async def complete(self, messages, tools=None, *, model=None) -> LLMResponse:
        self.call_count += 1
        return self._response


@pytest.mark.asyncio
async def test_router_uses_primary_when_healthy():
    primary = _MockProvider("primary", healthy=True)
    fallback = _MockProvider("fallback", healthy=True)
    router = ProviderRouter([primary, fallback])

    result = await router.complete([{"role": "user", "content": "hi"}])
    assert result.content == "mock response"
    assert primary.call_count == 1
    assert fallback.call_count == 0


@pytest.mark.asyncio
async def test_router_falls_back_when_primary_unhealthy():
    primary = _MockProvider("primary", healthy=False)
    fallback = _MockProvider("fallback", healthy=True)
    router = ProviderRouter([primary, fallback])

    result = await router.complete([{"role": "user", "content": "hi"}])
    assert result.content == "mock response"
    assert primary.call_count == 0
    assert fallback.call_count == 1


@pytest.mark.asyncio
async def test_router_raises_when_all_fail():
    p1 = _MockProvider("p1", healthy=False)
    p2 = _MockProvider("p2", healthy=False)
    router = ProviderRouter([p1, p2])

    with pytest.raises(RuntimeError, match="All providers failed"):
        await router.complete([{"role": "user", "content": "hi"}])


def test_router_requires_at_least_one_provider():
    with pytest.raises(ValueError):
        ProviderRouter([])
