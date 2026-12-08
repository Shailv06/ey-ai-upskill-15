import subprocess
import sys
import threading
import time
from pathlib import Path

import requests
from langchain_core.tools import tool

API_DIR = Path(__file__).resolve().parent
UPSKILL_DIR = API_DIR.parents[1]
CIS_PROJECT_DIR = UPSKILL_DIR / "17-capstone-part-1" / "cis-basic"
API_URL = "http://127.0.0.1:8000"
STARTUP_TIMEOUT_SECONDS = 90

_server_process: subprocess.Popen[bytes] | None = None
_startup_lock = threading.Lock()


def _api_is_ready() -> bool:
    try:
        response = requests.get(f"{API_URL}/health", timeout=1)
        if not response.ok:
            return False
        return response.json().get("service") == "cis-policy-api"
    except (requests.RequestException, ValueError):
        return False


def _ensure_api_started() -> None:
    global _server_process

    with _startup_lock:
        if _api_is_ready():
            return

        if _server_process is not None and _server_process.poll() is not None:
            _server_process = None

        if _server_process is None:
            if not CIS_PROJECT_DIR.is_dir():
                raise RuntimeError(f"CIS assistant project not found: {CIS_PROJECT_DIR}")

            _server_process = subprocess.Popen(
                [
                    sys.executable,
                    "-m",
                    "uvicorn",
                    "api:app",
                    "--app-dir",
                    str(API_DIR),
                    "--host",
                    "127.0.0.1",
                    "--port",
                    "8000",
                ],
                cwd=str(CIS_PROJECT_DIR),
            )

        deadline = time.monotonic() + STARTUP_TIMEOUT_SECONDS
        while time.monotonic() < deadline:
            if _api_is_ready():
                return

            if _server_process.poll() is not None:
                exit_code = _server_process.returncode
                _server_process = None
                raise RuntimeError(
                    f"CIS API exited during startup (exit code {exit_code}); "
                    "check its console output and dependencies"
                )

            time.sleep(0.5)

        raise TimeoutError(
            f"CIS API did not become ready within {STARTUP_TIMEOUT_SECONDS} seconds"
        )


@tool
def ask_cis(query: str) -> str:
    """Start the local CIS API if needed and retrieve CIS guidance for a query."""
    if not query.strip():
        raise ValueError("Query cannot be blank")

    _ensure_api_started()
    response = requests.post(
        f"{API_URL}/ask",
        json={"query": query},
        timeout=120,
    )
    response.raise_for_status()

    answer = response.json().get("answer")
    if not isinstance(answer, str) or not answer.strip():
        raise RuntimeError("CIS API returned no answer")

    return answer
