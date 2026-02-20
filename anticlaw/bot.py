"""Discord Gateway bot.

Security policy (enforced here, single location):
  - Only whitelisted user IDs may trigger agent processing.
  - Non-whitelisted messages are silently dropped (no reply, no log of content).
  - Bot ignores its own messages.
  - No inbound HTTP endpoints are opened.

Message flow:
  on_message
    → whitelist check (security.py)
    → strip bot mention / prefix
    → typing indicator
    → PrimaryAgent.run()
    → send reply (split if >2000 chars)
"""

from __future__ import annotations

import logging

import discord

from anticlaw.agents.primary import PrimaryAgent
from anticlaw.config import Settings
from anticlaw.memory.interface import InMemoryMemory, MemoryInterface
from anticlaw.security import is_allowed

log = logging.getLogger(__name__)

_MAX_DISCORD_MSG = 1990  # safe Discord message length limit (2000 - margin)


def build_bot(settings: Settings) -> "AntiClawBot":
    """Construct and wire up the bot with all dependencies."""
    from anticlaw.providers.router import build_provider_chain
    from anticlaw.tools.registry import build_default_registry

    router = build_provider_chain(settings)
    tool_registry = build_default_registry()
    memory: MemoryInterface = InMemoryMemory()

    agent = PrimaryAgent(
        router=router,
        tool_registry=tool_registry,
        max_iterations=settings.agent_max_iterations,
    )

    return AntiClawBot(
        settings=settings,
        agent=agent,
        memory=memory,
    )


class AntiClawBot(discord.Client):
    """Discord Gateway client.

    Gateway-only: no webhooks, no HTTP endpoints, no exposed ports.
    """

    def __init__(
        self,
        settings: Settings,
        agent: PrimaryAgent,
        memory: MemoryInterface,
    ) -> None:
        intents = discord.Intents.default()
        intents.message_content = True  # required for reading message text
        super().__init__(intents=intents)

        self._settings = settings
        self._agent = agent
        self._memory = memory

    async def on_ready(self) -> None:
        assert self.user is not None
        guild_count = len(self.guilds)
        log.info(
            "AntiClaw online — logged in as %s | connected to %d guild(s)",
            self.user.name,
            guild_count,
        )

    async def on_message(self, message: discord.Message) -> None:
        # 1. Ignore our own messages
        if message.author == self.user:
            return

        # 2. Whitelist check — silent drop for non-approved users
        if not is_allowed(message.author.id, self._settings):
            return

        # 3. Only respond to DMs or @mentions in guilds
        is_dm = isinstance(message.channel, discord.DMChannel)
        is_mention = self.user in message.mentions if self.user else False
        if not is_dm and not is_mention:
            return

        # 4. Extract clean message text
        user_text = message.content
        if self.user:
            user_text = user_text.replace(f"<@{self.user.id}>", "").strip()
            user_text = user_text.replace(f"<@!{self.user.id}>", "").strip()

        if not user_text:
            return

        # 5. Load conversation history for this channel
        session_id = str(message.channel.id)
        history = await self._memory.get_history(session_id)

        # 6. Show typing indicator while processing
        async with message.channel.typing():
            try:
                reply = await self._agent.run(user_text, history)
            except Exception as exc:
                log.error("Agent error: %s", type(exc).__name__)
                reply = "Sorry, I ran into an error. Please try again."

        # 7. Store this turn in memory (no content logged to console)
        await self._memory.append_turn(session_id, "user", user_text, agent="primary")
        await self._memory.append_turn(session_id, "assistant", reply, agent="primary")

        # 8. Send reply — split if over Discord's 2000-char limit
        await self._send_chunked(message.channel, reply)

    async def _send_chunked(
        self, channel: discord.abc.Messageable, text: str
    ) -> None:
        """Send *text* as one or more Discord messages, respecting the char limit."""
        if not text:
            return
        chunks = [
            text[i : i + _MAX_DISCORD_MSG]
            for i in range(0, len(text), _MAX_DISCORD_MSG)
        ]
        for chunk in chunks:
            await channel.send(chunk)
