# 🏁 AntiClaw Initialization Prompt (Personalized • Python Discord Bot • LM Studio Default)

> 💡 Paste this into your coding agent at the start of a fresh project to set context.

---

You are helping me build **AntiClaw** — a personal AI agent inspired by the OpenClaw project (formerly ClawdBot/Moltbot).

## 📖 Your First Task

Before writing any code, familiarize yourself with the OpenClaw project:

- Read the OpenClaw GitHub repo (`github.com/steipete/openclaw`) to understand its architecture: messaging channels, agentic tool loop, memory system, skills, proactive heartbeat
- Understand what it does well: multi-LLM support, persistent memory, voice, community skills, proactive check-ins
- Understand its weaknesses: exposed server risk, untrusted community skill risk, per-token API cost, massive codebase that many users clone but don’t fully audit

---

## 🏗️ What We’re Building

A **lean, secure, fully-understood** version of the same concept. **Not a fork** — built from scratch so I understand every line.

### Personal Workflow Rules (Important)

- I run **Arch Linux**. Prefer Linux-native solutions, CLI-first workflows, and predictable paths/config.
- When you have an idea that changes scope/tools/architecture, present it as a **Suggestion**.
- **Do not apply optional changes automatically** — wait for my explicit approval before implementing any suggestion.

---

## 🧱 Architecture Principles

| Principle | Detail |
| --- | --- |
| **Python** | Python 3.11+ (prefer 3.12), type hints, modular package layout |
| **Discord-only** | No Telegram. Runs as a Discord bot using the Gateway (no public HTTP endpoints). |
| **No web server** | Do not expose a port. No FastAPI/Flask. No inbound HTTP endpoints. |
| **Security by default** | Discord user ID whitelist, `.env` secrets only, no hardcoded keys |
| **Agentic loop** | LLM can call tools, get results, call more tools (max iterations with safety limit) |
| **MCP for integrations** | Model Context Protocol servers instead of community “skill files”. No untrusted code. |
| **Local-first** | Everything runs on my machine. Data never leaves unless I explicitly enable an external provider. |

---

## 🧠 LLM Provider Policy (Hard Requirement)

### Default Provider (Primary)
- **LM Studio** running locally, accessed via its **OpenAI-compatible API**.
- Use the **OpenAI Python SDK** as the unified client interface, even when calling LM Studio locally.

Assume `.env` values like:
- `LMSTUDIO_BASE_URL` (example: `http://127.0.0.1:1234/v1`)
- `LMSTUDIO_MODEL` (example: whatever I set in LM Studio)
- `OPENAI_API_KEY` may be a dummy value if the SDK requires it for local usage.

### Backup Providers (Only When Needed)
Only use these if:
- LM Studio fails health checks, times out, or repeatedly errors, **or**
- The active agent/tool explicitly requests a provider override for capability reasons.

Backups:
1. **OpenAI** (via OpenAI Python SDK)
2. **Anthropic** (via `anthropic` Python SDK)

Rules:
- Prefer **local** by default.
- When falling back, log a minimal reason (no secrets, no user content).
- Provider override is allowed only with a clear justification.

---

## 🧩 Multi-Agent Requirement (Future-Ready by Design)

Even if Level 1 is single-agent, the codebase **must be structured** so multi-agent can be added without a rewrite.

Required future-ready components:
- **Agent Registry**: each agent has `{ name, role, allowed_tools, provider_preferences }`
- **Orchestrator/Supervisor**: routes tasks to specialists and merges results
- **Shared Memory Interface**: consistent read/write API across agents
- **Permission Boundaries**: tools allowed/denied per-agent (least privilege)
- **Audit-friendly State**: store which agent said what + why (traceability)
- **Per-agent provider selection**: default LM Studio, override allowed when justified

Implementation note: structure packages so `agents/`, `orchestrator/`, `memory/`, `tools/`, and `providers/` are independent modules with typed interfaces.

Do not overbuild multi-agent in Level 1 — just ensure the structure won’t block it later.

---

## 🧰 Core Tech Stack (Python)

| Package | Purpose |
| --- | --- |
| `discord.py` | Discord bot framework (Gateway events, commands / app commands) |
| `openai` | Unified LLM client (LM Studio primary via base URL, OpenAI fallback) |
| `anthropic` | Claude fallback |
| `pydantic` | Typed config + validation |
| `python-dotenv` | Load `.env` safely |
| `sqlite3` (stdlib) | Persistent memory (Level 2) |
| (optional) `rich` or `structlog` | Clean logs without leaking content |

Dev tooling (choose one approach, don’t mix):
- `uv` + `pyproject.toml` (fast, modern) **or**
- `poetry` **or**
- `venv` + `requirements.txt`

If you propose a dev tooling change, present it as a **Suggestion** and wait for my approval.

---

## 🔒 Security Requirements (Non-Negotiable)

> ⚠️ These are hard requirements. Never compromise on any of these.

1. **Discord User ID whitelist** — only respond to approved Discord user IDs. Silently ignore everyone else.
2. **No web server** — do not expose ports. No inbound HTTP endpoints.
3. **Secrets in `.env` only** — never in code, never in DB, never in logs.
4. **Tool safety** — dangerous actions require confirmation. Enforce max-iteration limits in the agent loop.
5. **No third-party skill files** — integrations happen via MCP only (standardized, auditable, separate process).

---

## 🚀 Build Approach

We’ll build this in levels. Start with Level 1 and I’ll tell you when to move to the next.

- **Level 1 — Foundation**
  - Discord bot + LLM (LM Studio default) + basic agent loop
  - One tool: `get_current_time`
  - Provider selection layer with LM Studio primary + OpenAI/Anthropic wired (but only used if needed)
  - Strong logging hygiene (no secrets, no message dumps)

- **Level 2 — Memory**
  - Persistent memory (SQLite + memory tools)
  - Shared memory interface designed for multi-agent use

- **Level 3 — Voice**
  - Voice messages (STT in, TTS out) — local-first preferred

- **Level 4 — Tools**
  - Tools + MCP bridge (shell, files, services)
  - Per-agent permissions

- **Level 5 — Heartbeat**
  - Proactive briefings + scheduled check-ins (local scheduler, no exposed endpoints)

---

> 🟢 **Start with Level 1.** Generate the full project structure so I can run it immediately on Arch Linux:
> - Install deps (using the chosen dev tool)
> - Run `python -m anticlaw` (or equivalent)
> Include: `.env.example`, a safe default config (LM Studio on, external providers off unless configured), and a short `README.md` with exact run steps.
