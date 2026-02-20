# AntiClaw

Personal AI-agent Discord bot — local-first, agentic loop, MCP-ready.

> **Level 1** — Foundation: Discord bot + LM Studio agent loop + `get_current_time` tool.

---

## Requirements

- **Python 3.11+** (3.12 recommended)
- **[uv](https://docs.astral.sh/uv/getting-started/installation/)** — fast Python package manager
- **LM Studio** running locally with a chat model loaded and its server started
- A Discord bot token (see setup below)

---

## Quick Start (Arch Linux)

### 1. Install `uv` (if not already installed)

```bash
curl -LsSf https://astral.sh/uv/install.sh | sh
# or via pacman AUR: yay -S uv
```

### 2. Clone / enter the project directory

```bash
cd /path/to/AntiClaw
```

### 3. Install dependencies

```bash
uv sync
```

### 4. Configure environment

```bash
cp .env.example .env
$EDITOR .env          # fill in DISCORD_TOKEN and ALLOWED_USER_IDS at minimum
```

Required values:
| Variable | Description |
|---|---|
| `DISCORD_TOKEN` | Bot token from Discord Developer Portal |
| `ALLOWED_USER_IDS` | Your Discord user ID (comma-separated if multiple) |
| `LMSTUDIO_BASE_URL` | LM Studio server URL (default: `http://127.0.0.1:1234/v1`) |
| `LMSTUDIO_MODEL` | Model name as shown in LM Studio |

### 5. Start LM Studio

Open LM Studio → load a model → **Start Server** (port 1234 by default).

### 6. Run the bot

```bash
uv run python -m anticlaw
```

Or, after installing as a script:
```bash
uv run anticlaw
```

The bot will log its startup status. DM it on Discord to start chatting.

---

## Discord Bot Setup

1. Go to [discord.com/developers/applications](https://discord.com/developers/applications)
2. Create a new application → **Bot** → **Reset Token** → copy it to `DISCORD_TOKEN`
3. Enable **Message Content Intent** under Bot → Privileged Gateway Intents
4. Invite the bot to your server with the **bot** scope + **Send Messages** + **Read Message History** permissions
5. Find your own Discord user ID: Settings → Advanced → **Developer Mode** → right-click your name → **Copy ID**

---

## Running Tests

```bash
uv run pytest
```

---

## Architecture

```
anticlaw/
├── __main__.py          # Entrypoint
├── bot.py               # Discord Gateway client (whitelist enforced)
├── config.py            # Pydantic Settings (loads .env)
├── security.py          # Whitelist helper
├── logging_setup.py     # Structured logging (no secrets/content)
├── providers/           # LLM provider layer
│   ├── base.py          #   Abstract interface
│   ├── lmstudio.py      #   LM Studio (primary, local)
│   ├── openai_provider.py #  OpenAI (fallback)
│   ├── anthropic_provider.py # Anthropic (fallback)
│   └── router.py        #   Health-check + fallback logic
├── tools/               # Tool layer
│   ├── base.py          #   Abstract Tool interface
│   ├── get_current_time.py # Level 1 tool
│   └── registry.py      #   Tool registry
├── agents/              # Agent layer
│   ├── base.py          #   Abstract Agent + AgentConfig
│   ├── registry.py      #   Agent registry (multi-agent ready)
│   └── primary.py       #   Primary agent with agentic loop
├── orchestrator/        # Orchestrator stub (multi-agent Level N)
└── memory/              # Memory layer
    └── interface.py     #   Abstract interface (SQLite in Level 2)
```

---

## Levels Roadmap

| Level | Feature |
|---|---|
| **1** ✅ | Foundation: Discord + LM Studio + agent loop + `get_current_time` |
| 2 | Persistent memory (SQLite) |
| 3 | Voice (STT/TTS, local-first) |
| 4 | Tools + MCP bridge |
| 5 | Proactive heartbeat / scheduled check-ins |
