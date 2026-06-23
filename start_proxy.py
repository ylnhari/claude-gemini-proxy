import argparse
import json
import os
from pathlib import Path
import shutil
import socket
import subprocess
import sys

from dotenv import load_dotenv

load_dotenv()

# Default values
DEFAULT_PORT = 4000
DEFAULT_CONFIG = "litellm_config.yaml"
DEFAULT_HOST = "localhost"

SCRIPT_DIR = Path(__file__).parent


def _find_ports_file() -> dict | None:
    for parent in [SCRIPT_DIR] + list(SCRIPT_DIR.parents):
        pf = parent / "ports.json"
        if pf.is_file():
            return json.loads(pf.read_text(encoding="utf-8"))
    return None


def get_registered_port() -> int:
    registry = _find_ports_file()
    if registry is not None:
        entry = registry.get("registry", {}).get("claude-gemini-proxy")
        if entry is not None:
            return int(entry["port"])
    return DEFAULT_PORT


def is_port_in_use(port: int, host: str = "localhost") -> bool:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        return s.connect_ex((host, port)) == 0


def start_proxy():
    ap = argparse.ArgumentParser(description="LiteLLM proxy launcher")
    ap.add_argument(
        "--port",
        type=int,
        default=None,
        help="Port to bind (overrides PROXY_PORT / ports.json registry)",
    )
    args, _ = ap.parse_known_args()
    if args.port is not None:
        port = args.port
    else:
        port = int(os.getenv("PROXY_PORT", get_registered_port()))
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

    print(f"Starting LiteLLM proxy on {host}:{port} using config {config_file}...")
    return subprocess.Popen([litellm_cmd, "--config", config_file, "--port", str(port)], env=env)


if __name__ == "__main__":
    proc = start_proxy()
    proc.wait()
