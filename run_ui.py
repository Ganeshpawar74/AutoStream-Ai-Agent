"""
run_ui.py — convenience launcher for local development

Features:
- Creates a virtual environment at .venv (if missing)
- Installs dependencies from requirements.txt into the venv
- Starts the FastAPI backend (uvicorn api_main:app --reload) using the venv python
- Waits until /chat responds, then opens the local `web_chat/index.html` in the default browser
- Prints status messages and helpful quick-test curl command

Usage: python run_ui.py

Notes:
- On Windows run in PowerShell or cmd. The script will create and use a `.venv` directory.
- It does not "activate" the venv in the current shell (activation is shell-specific). Instead it invokes the venv's python directly.
"""

from __future__ import annotations
import os
import sys
import subprocess
import time
import shutil
import platform
import signal
import webbrowser
import json
from pathlib import Path
from urllib.request import Request, urlopen
from urllib.error import URLError, HTTPError

PROJECT_ROOT = Path(__file__).parent.resolve()
VENV_DIR = PROJECT_ROOT / ".venv"
REQUIREMENTS = PROJECT_ROOT / "requirements.txt"
API_URL = "http://127.0.0.1:8000/chat"
WEB_UI_FILE = PROJECT_ROOT / "web_chat" / "index.html"

UVICORN_CMD = ["-m", "uvicorn", "api_main:app", "--reload"]


def _venv_python() -> str:
    system = platform.system()
    if system == "Windows":
        return str(VENV_DIR / "Scripts" / "python.exe")
    return str(VENV_DIR / "bin" / "python")


def ensure_venv() -> str:
    if not VENV_DIR.exists():
        print("Creating virtual environment at .venv...")
        subprocess.check_call([sys.executable, "-m", "venv", str(VENV_DIR)])
    else:
        print("Using existing virtual environment at .venv")
    py = _venv_python()
    if not Path(py).exists():
        raise RuntimeError(f"Expected python executable not found in venv: {py}")
    return py


def install_requirements(py: str):
    print("Installing dependencies into the venv (this may take a moment)...")
    subprocess.check_call([py, "-m", "pip", "install", "-r", str(REQUIREMENTS)])


def start_uvicorn(py: str) -> subprocess.Popen:
    print("Starting FastAPI backend (uvicorn) ...")
    # Start uvicorn as a child process using the venv python
    proc = subprocess.Popen([py] + UVICORN_CMD, cwd=str(PROJECT_ROOT))
    return proc


def wait_for_backend(timeout: int = 30) -> bool:
    print(f"Waiting for backend at {API_URL} to become ready (timeout {timeout}s)...")
    start = time.time()
    payload = json.dumps({"message": "ping"}).encode("utf-8")
    headers = {"Content-Type": "application/json"}
    while time.time() - start < timeout:
        try:
            req = Request(API_URL, data=payload, headers=headers, method="POST")
            with urlopen(req, timeout=3) as res:
                if res.status == 200:
                    print("Backend ready.")
                    return True
        except (URLError, HTTPError, ConnectionRefusedError):
            time.sleep(0.5)
    print("Timeout waiting for backend to start.")
    return False


def open_web_ui():
    # Prefer opening the served UI (same origin) if available
    served_url = "http://127.0.0.1:8000/web/index.html"
    try:
        # Quick check to see if server is up and serving the UI
        req = Request(served_url)
        with urlopen(req, timeout=2) as _:
            print(f"Opening web UI (served): {served_url}")
            webbrowser.open_new_tab(served_url)
            return
    except Exception:
        pass

    # Fallback: open local file if present
    if WEB_UI_FILE.exists():
        file_url = WEB_UI_FILE.as_uri()
        print(f"Opening web UI (file): {file_url}")
        webbrowser.open_new_tab(file_url)
    else:
        print(f"Warning: {WEB_UI_FILE} not found. Open the web UI manually.")
        return


def print_summary():
    print("\n---")
    print("Web UI running at web_chat/index.html, backend at http://localhost:8000")
    print("Quick test (curl):")
    print(f"  curl -X POST \"{API_URL}\" -H \"Content-Type: application/json\" -d '{json.dumps({'message':'Hi'})}'")
    print("---\n")


def main():
    try:
        py = ensure_venv()
        install_requirements(py)

        uv_proc = start_uvicorn(py)

        try:
            ok = wait_for_backend(timeout=30)
            if ok:
                open_web_ui()
                print_summary()
            else:
                print("Backend did not become ready. Check logs for details.")

            # wait until the uvicorn process exits or user interrupts
            print("Press Ctrl+C to stop the backend and exit.")
            while True:
                time.sleep(1)
                if uv_proc.poll() is not None:
                    print(f"Backend exited (code={uv_proc.returncode}). Exiting run_ui.")
                    break

        finally:
            if uv_proc.poll() is None:
                print("Stopping backend process...")
                uv_proc.terminate()
                try:
                    uv_proc.wait(timeout=5)
                except subprocess.TimeoutExpired:
                    uv_proc.kill()
    except KeyboardInterrupt:
        print("Interrupted by user. Exiting.")
    except Exception as exc:
        print(f"Error: {exc}")
        sys.exit(1)


if __name__ == "__main__":
    main()
