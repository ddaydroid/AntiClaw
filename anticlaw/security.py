"""Security helpers — whitelist enforcement.

This module exists purely to keep policy in one auditable place.
The bot calls `is_allowed()` before processing any message.
"""

from __future__ import annotations

from anticlaw.config import Settings


def is_allowed(user_id: int, settings: Settings) -> bool:
    """Return True if *user_id* is in the configured whitelist.

    Non-whitelisted users are silently ignored — the bot never reveals
    that a whitelist exists or that their message was received.
    """
    return user_id in settings.allowed_user_ids
