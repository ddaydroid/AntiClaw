"""Provider router — health-check-based fallback chain.

Priority: LM Studio (local) → OpenAI → Anthropic.
The router never logs message content or API keys.
When falling back it logs only the provider name and a minimal reason.
"""

from __future__ import annotations

import logging
from typing import Any

from anticlaw.config import Settings
from anticlaw.providers.anthropic_provider import AnthropicProvider
from anticlaw.providers.base import LLMProvider, LLMResponse
from anticlaw.providers.lmstudio import LMStudioProvider
from anticlaw.providers.openai_provider import OpenAIProvider

log = logging.getLogger(__name__)


def build_provider_chain(settings: Settings) -> "ProviderRouter":
    """Construct the ordered provider chain from settings."""
    providers: list[LLMProvider] = [
        LMStudioProvider(
            base_url=settings.lmstudio_base_url,
            model=settings.lmstudio_model,
        ),
        OpenAIProvider(
            api_key=settings.openai_api_key,
            model=settings.openai_model,
        ),
        AnthropicProvider(
            api_key=settings.anthropic_api_key,
            model=settings.anthropic_model,
        ),
    ]
    return ProviderRouter(providers)


class ProviderRouter:
    """Routes completion requests through prioritised providers.

    On each call it tries the primary provider first. If that provider
    fails its health check *or* raises during completion, it logs a
    minimal fallback reason and tries the next provider in the chain.

    No user message content is ever included in log output.
    """

    def __init__(self, providers: list[LLMProvider]) -> None:
        if not providers:
            raise ValueError("ProviderRouter requires at least one provider")
        self._providers = providers

    @property
    def providers(self) -> list[LLMProvider]:
        return list(self._providers)

    async def complete(
        self,
        messages: list[dict[str, Any]],
        tools: list[dict[str, Any]] | None = None,
        *,
        model: str | None = None,
    ) -> LLMResponse:
        """Try each provider in order; raise if all fail."""
        last_error: Exception | None = None

        for provider in self._providers:
            healthy = await provider.health_check()
            if not healthy:
                log.warning(
                    "Provider '%s' failed health check — skipping", provider.name
                )
                continue

            try:
                log.debug("Sending request via provider '%s'", provider.name)
                response = await provider.complete(messages, tools, model=model)
                return response
            except Exception as exc:
                log.warning(
                    "Provider '%s' raised during completion — reason: %s",
                    provider.name,
                    type(exc).__name__,  # only the exception type, never message content
                )
                last_error = exc

        raise RuntimeError(
            "All providers failed. Last error: "
            + (type(last_error).__name__ if last_error else "unknown")
        )
