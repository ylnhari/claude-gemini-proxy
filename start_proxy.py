import argparse
import os
from pathlib import Path
import shutil
import socket

import portlib
import subprocess
import sys

from dotenv import load_dotenv

load_dotenv()

# Default values
DEFAULT_PORT = 4000
DEFAULT_CONFIG = "litellm_config.yaml"
DEFAULT_HOST = "127.0.0.1"  # never 0.0.0.0: this gateway is unauthenticated
# and forwards a real API key

SCRIPT_DIR = Path(__file__).parent
PROJECT_KEY = "claude-gemini-proxy"


def valid_port(value: int | str) -> int:
    """Parse a TCP port and reject values the proxy cannot bind."""
    try:
        port = int(value)
    except (TypeError, ValueError):
        raise argparse.ArgumentTypeError("port must be an integer from 1 to 65535") from None
    if not 1 <= port <= 65535:
        raise argparse.ArgumentTypeError("port must be between 1 and 65535")
    return port


def get_registered_port() -> int:
    """Shared resolver. 4000 stays the documented open-source default;
    a ports.json entry wins on a machine that has one."""
    return portlib.resolve_port(
        PROJECT_KEY, env_var="PROXY_PORT", default=DEFAULT_PORT, start=SCRIPT_DIR
    )


def is_port_in_use(port: int, host: str = "localhost") -> bool:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        return s.connect_ex((host, port)) == 0


def start_proxy():
    ap = argparse.ArgumentParser(description="LiteLLM proxy launcher")
    ap.add_argument(
        "--port",
        type=valid_port,
        default=None,
        help="Port to bind (overrides PROXY_PORT / ports.json registry)",
    )
    args, _ = ap.parse_known_args()
    try:
        port = args.port if args.port is not None else valid_port(get_registered_port())
    except (argparse.ArgumentTypeError, portlib.PortError) as e:
        ap.error(str(e))
    config_file = os.getenv("PROXY_CONFIG", DEFAULT_CONFIG)
    host = os.getenv("PROXY_HOST", DEFAULT_HOST)

    if is_port_in_use(port, host):
        print(f"Error: Port {port} on {host} is already in use. Exiting.")
        sys.exit(1)

    env = os.environ.copy()

    litellm_cmd = shutil.which("litellm")
    if litellm_cmd is None:
        print("Error: 'litellm' not found in PATH.")
        sys.exit(1)

    # --host MUST be passed. litellm's own default is 0.0.0.0 and it reads the
    # HOST env var, not PROXY_HOST — so omitting this silently published an
    # unauthenticated gateway that injects GEMINI_API_KEY into every request.
    print(f"Starting LiteLLM proxy on {host}:{port} using config {config_file}...")
    return subprocess.Popen(
        [litellm_cmd, "--config", config_file, "--host", host, "--port", str(port)], env=env
    )


if __name__ == "__main__":
    proc = start_proxy()
    proc.wait()
