"""AntiClaw entrypoint — run as `python -m anticlaw` or `anticlaw`."""

from __future__ import annotations

import asyncio
import sys

from anticlaw.config import Settings
from anticlaw.logging_setup import configure_logging


def main() -> None:
    """Synchronous entrypoint required by pyproject.toml [project.scripts]."""
    settings = Settings()  # type: ignore[call-arg]
    configure_logging(settings.log_level)

    import logging
    log = logging.getLogger(__name__)
    log.info("AntiClaw starting up")

    try:
        asyncio.run(_async_main(settings))
    except KeyboardInterrupt:
        log.info("Shutdown requested — goodbye")
        sys.exit(0)


async def _async_main(settings: Settings) -> None:
    import logging
    log = logging.getLogger(__name__)

    from anticlaw.bot import build_bot

    bot = build_bot(settings)
    log.info("Connecting to Discord…")
    await bot.start(settings.discord_token)


if __name__ == "__main__":
    main()
