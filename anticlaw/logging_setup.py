"""Logging configuration.

Rules:
  - Never log message content.
  - Never log secrets, tokens, or API keys.
  - Never log user IDs in payloads (only in security decisions, redacted).
  - Log level is controlled via config (LOG_LEVEL env var).
"""

from __future__ import annotations

import logging
import sys


_CONFIGURED = False


def configure_logging(level: str = "INFO") -> None:
    """Set up root logger with a clean formatter. Idempotent."""
    global _CONFIGURED
    if _CONFIGURED:
        return

    numeric_level = getattr(logging, level.upper(), logging.INFO)

    formatter = logging.Formatter(
        fmt="%(asctime)s  %(levelname)-8s  %(name)s — %(message)s",
        datefmt="%Y-%m-%dT%H:%M:%S",
    )

    handler = logging.StreamHandler(sys.stdout)
    handler.setFormatter(formatter)

    root = logging.getLogger()
    root.setLevel(numeric_level)
    root.addHandler(handler)

    # Suppress noisy third-party loggers at WARNING+
    for noisy in ("discord", "discord.http", "discord.gateway", "httpx", "httpcore"):
        logging.getLogger(noisy).setLevel(logging.WARNING)

    _CONFIGURED = True
