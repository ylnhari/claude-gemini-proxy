# Maintenance notes — 2026-09-27

## Purpose and baseline

Claude Gemini Proxy is a local LiteLLM gateway with an optional Claude Code launcher. The launcher accepted explicit and resolved ports without checking whether they fit the TCP port range, leaving LiteLLM to fail later with a lower-level bind error.

## Changes

The proxy launcher now validates explicit, environment, and registry-selected ports as integers in the range 1–65535. Invalid resolved values produce an argparse error with a direct correction message before the LiteLLM process is located or started. The documented default remains unchanged.

## Verification

- `PYTHON_DOTENV_DISABLED=true python -m unittest discover -s tests -p 'test_*.py' -v` — 23 tests passed, including 3 launcher port checks and the vendored port resolver contract.
- `python -m py_compile start_proxy.py tests/test_start_proxy.py` and `git diff --check` — passed.

Tests disabled dotenv loading and did not start LiteLLM, bind a port, access a provider, or use credentials.

## Remaining limits and preserved work

The tests validate launcher input and resolver behavior; they do not exercise a real LiteLLM installation or provider connection. The worktree was clean at inspection, so there were no pre-existing edits to preserve.
