"""Configuration — loaded from .env via pydantic-settings.

All secrets live in the .env file only. Never log or expose these values.
"""

from __future__ import annotations

from pydantic import field_validator, model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Bot configuration. Values are read from environment / .env file."""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )

    # ── Discord ───────────────────────────────────────────────────────────────
    discord_token: str
    """Bot token from the Discord Developer Portal."""

    allowed_user_ids: list[int]
    """Whitelist of Discord user IDs that may interact with the bot."""

    # ── LM Studio (primary / local) ───────────────────────────────────────────
    lmstudio_base_url: str = "http://127.0.0.1:1234/v1"
    lmstudio_model: str = "local-model"

    # ── OpenAI (fallback only) ────────────────────────────────────────────────
    openai_api_key: str = "sk-placeholder"
    openai_model: str = "gpt-4o-mini"

    # ── Anthropic (fallback only) ─────────────────────────────────────────────
    anthropic_api_key: str = ""
    anthropic_model: str = "claude-3-haiku-20240307"

    # ── Agent behaviour ───────────────────────────────────────────────────────
    agent_max_iterations: int = 10
    """Hard limit on tool-call iterations per user message."""

    # ── Logging ───────────────────────────────────────────────────────────────
    log_level: str = "INFO"

    # ── Validators ────────────────────────────────────────────────────────────

    @field_validator("allowed_user_ids", mode="before")
    @classmethod
    def parse_user_ids(cls, v: object) -> list[int]:
        """Accept a single int, a comma-separated string, or a list of ints.

        pydantic-settings may coerce a single env-var value to int before
        this validator runs, so we handle that case explicitly.
        """
        if isinstance(v, int):
            return [v]
        if isinstance(v, str):
            return [int(uid.strip()) for uid in v.split(",") if uid.strip()]
        if isinstance(v, list):
            return [int(uid) for uid in v]
        raise ValueError("allowed_user_ids must be a comma-separated string or list")

    @model_validator(mode="after")
    def validate_required_secrets(self) -> "Settings":
        if not self.discord_token:
            raise ValueError("DISCORD_TOKEN must be set in your .env file")
        if not self.allowed_user_ids:
            raise ValueError(
                "ALLOWED_USER_IDS must contain at least one Discord user ID"
            )
        return self
