import os
import shutil
import socket
import subprocess
import sys

from dotenv import load_dotenv

load_dotenv()

# Default values
DEFAULT_PORT = "4000"
DEFAULT_CONFIG = "litellm_config.yaml"
DEFAULT_HOST = "localhost"


def is_port_in_use(port: int, host: str = "localhost") -> bool:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        return s.connect_ex((host, port)) == 0


def start_proxy():
    port = int(os.getenv("PROXY_PORT", DEFAULT_PORT))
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
