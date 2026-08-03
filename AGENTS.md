# Agent Instructions — claude-gemini-proxy

> **Setup:** copy `AGENTIC.local.md.example` → `AGENTIC.local.md` (gitignored, auto-loaded if present) and fill in your machine-local values. Personal/global preferences live in your own agent's global instructions file.

## Role
Maintain a LiteLLM proxy that bridges Claude Code (Anthropic API format) ↔ Google Gemini API. Keep it working, minimal, and free-tier safe.

## Context
Used to run Gemini models inside Claude Code. The proxy translates Anthropic-format requests to Gemini and back.

**Key insight:** This project exists purely as infrastructure — it has no business logic. Changes should be minimal and targeted.

## Architecture

```
litellm_config.yaml      # Model routing config — primary file to edit for model changes
start_proxy.py           # Starts LiteLLM proxy
start_claude.py          # Starts Claude Code pointed at the proxy
scripts/                 # Model availability checker, helpers
all_models.json          # Cached model list from last check
model_checker_results.json
```

## Credentials
- `GEMINI_API_KEY` — the same key you use for your other Gemini projects. Set in environment or `.env`.
- Never commit API keys. Check `.gitignore` before adding files.

## Rules
1. **Free tier only.** Only route to Gemini free-tier models. No paid model endpoints.
2. **Minimal changes.** This is glue code — don't refactor it unless something is broken.
3. **Model list can go stale.** Run `scripts/` checker to refresh `all_models.json` periodically.
4. When `litellm_config.yaml` is updated, restart the proxy for changes to take effect.

## Running
```bash
# Install (uv recommended)
uv sync
# Start proxy
python start_proxy.py
# In another terminal, start Claude Code via proxy
python start_claude.py
```
