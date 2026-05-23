#!/usr/bin/env python3
"""Lightweight environment check for development and release installs."""

from __future__ import annotations

import importlib
import os
import shutil
import subprocess
import sys
from pathlib import Path


BASE_DIR = Path(__file__).resolve().parent.parent
PYTHON_IMPORTS = (
    "django",
    "chromadb",
    "openai",
    "faster_whisper",
    "edge_tts",
)


def status_line(ok: bool, label: str, detail: str = "") -> bool:
    marker = "OK" if ok else "FAIL"
    suffix = f" - {detail}" if detail else ""
    print(f"[{marker}] {label}{suffix}")
    return ok


def check_python_imports() -> bool:
    ok = True
    for module_name in PYTHON_IMPORTS:
        try:
            importlib.import_module(module_name)
            status_line(True, f"Python import {module_name}")
        except Exception as exc:
            ok = False
            status_line(False, f"Python import {module_name}", str(exc))
    return ok


def check_command(command: str) -> bool:
    path = shutil.which(command)
    if not path:
        return status_line(False, command, "not found")
    try:
        result = subprocess.run([command, "--version"], capture_output=True, text=True, timeout=10)
        first_line = (result.stdout or result.stderr).splitlines()[0] if (result.stdout or result.stderr) else path
    except Exception:
        first_line = path
    return status_line(True, command, first_line)


def check_env_file() -> bool:
    env_path = BASE_DIR / ".env"
    if not env_path.exists():
        return status_line(False, ".env", "missing; copy .env.example to .env")

    raw = env_path.read_text(encoding="utf-8")
    ok = True
    for key in ("MIMO_API_KEY",):
        value = ""
        for line in raw.splitlines():
            if line.startswith(f"{key}="):
                value = line.split("=", 1)[1].strip()
                break
        ok = status_line(bool(value), key, "set" if value else "empty") and ok
    for key in ("MIMO_MODEL", "MIMO_BASE_URL"):
        value = ""
        for line in raw.splitlines():
            if line.startswith(f"{key}="):
                value = line.split("=", 1)[1].strip()
                break
        status_line(True, key, value or "default")
    return ok


def main() -> int:
    print(f"Project: {BASE_DIR}")
    checks = [
        check_python_imports(),
        check_command("ffmpeg"),
        check_command("node"),
        check_command("npm"),
        check_env_file(),
    ]
    return 0 if all(checks) else 1


if __name__ == "__main__":
    raise SystemExit(main())
