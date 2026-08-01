import subprocess
import sys
import os
import shutil
from pathlib import Path

import portlib

# Default values
DEFAULT_PROXY_PORT = 4000
PROJECT_KEY = "claude-gemini-proxy"
DEFAULT_MODEL = "gemini-3.1-flash-lite-preview"
DEFAULT_API_KEY = "sk-dummy"  # pragma: allowlist secret
DEFAULT_AUTH_TOKEN = "sk-dummy"  # pragma: allowlist secret
DEFAULT_DISABLE_BETAS = "1"


def start_claude():
    # Resolve exactly the way start_proxy.py does, or the two halves disagree:
    # this used to hardcode 4000, so pointing the proxy anywhere else silently
    # left Claude Code talking to nothing.
    proxy_port = portlib.resolve_port(
        PROJECT_KEY,
        env_var="PROXY_PORT",
        default=DEFAULT_PROXY_PORT,
        start=Path(__file__).resolve().parent,
    )
    model = os.getenv("ANTHROPIC_MODEL", DEFAULT_MODEL)
    api_key = os.getenv("ANTHROPIC_API_KEY", DEFAULT_API_KEY)
    auth_token = os.getenv("ANTHROPIC_AUTH_TOKEN", DEFAULT_AUTH_TOKEN)
    disable_betas = os.getenv("CLAUDE_CODE_DISABLE_EXPERIMENTAL_BETAS", DEFAULT_DISABLE_BETAS)

    env = os.environ.copy()

    env["ANTHROPIC_BASE_URL"] = f"http://127.0.0.1:{proxy_port}"
    env["ANTHROPIC_API_KEY"] = api_key
    env["ANTHROPIC_AUTH_TOKEN"] = auth_token
    env["ANTHROPIC_MODEL"] = model
    env["CLAUDE_CODE_DISABLE_EXPERIMENTAL_BETAS"] = disable_betas

    print("\nEnvironment variables set:")
    print(f"   Model   : {model}")
    print(f"   Base URL: http://localhost:{proxy_port}")

    claude_cmd = shutil.which("claude")
    if claude_cmd is None:
        print("Error: 'claude' not found in PATH. Is Claude Code installed?")
        sys.exit(1)

    print("\nStarting Claude Code with Gemini...")
    print("========================================")

    try:
        subprocess.run([claude_cmd], env=env)
    except KeyboardInterrupt:
        print("\nClaude Code session ended.")
    except FileNotFoundError:
        print(f"Error: Could not execute '{claude_cmd}'")
        sys.exit(1)


if __name__ == "__main__":
    start_claude()
