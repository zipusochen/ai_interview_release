#!/usr/bin/env python3
"""Build a clean handoff directory and tar.gz archive for release delivery."""

from __future__ import annotations

import argparse
import shutil
import tarfile
from datetime import date
from pathlib import Path


BASE_DIR = Path(__file__).resolve().parent.parent
DEFAULT_OUTPUT = BASE_DIR / "build" / "ai_interview_release"
DEFAULT_ARCHIVE = BASE_DIR / "build" / f"ai_interview_release_{date.today():%Y%m%d}_with_key.tar.gz"

INCLUDE_PATHS = (
    ".env",
    ".env.example",
    ".gitignore",
    "README.md",
    "requirements.txt",
    "manage.py",
    "main.py",
    "interview_core.py",
    "config",
    "interview_api",
    "voice_input",
    "frontend/index.html",
    "frontend/package.json",
    "frontend/package-lock.json",
    "frontend/vite.config.js",
    "frontend/src",
    "frontend/public",
    "generated_question_bank",
    "chroma_db",
    "assets",
    "scripts",
    "docs",
    "icon.png",
    "logo.jpg",
)

EXCLUDE_DIR_NAMES = {"__pycache__", "node_modules", "dist", ".venv", ".git", ".agents", ".codex"}
EXCLUDE_SUFFIXES = {".pyc", ".pyo"}


def ignore_patterns(directory: str, names: list[str]) -> set[str]:
    ignored = set()
    for name in names:
        path = Path(directory) / name
        if name in EXCLUDE_DIR_NAMES:
            ignored.add(name)
        elif path.suffix in EXCLUDE_SUFFIXES:
            ignored.add(name)
    return ignored


def copy_path(source: Path, destination: Path) -> None:
    if not source.exists():
        return
    if source.is_dir():
        shutil.copytree(source, destination, ignore=ignore_patterns)
    else:
        destination.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(source, destination)


def main() -> int:
    parser = argparse.ArgumentParser(description="Create a clean release handoff directory and tar.gz archive.")
    parser.add_argument("--output", default=str(DEFAULT_OUTPUT), help="Output directory.")
    parser.add_argument("--archive", default=str(DEFAULT_ARCHIVE), help="Output .tar.gz archive path.")
    parser.add_argument("--no-archive", action="store_true", help="Only create the output directory.")
    args = parser.parse_args()

    output = Path(args.output).resolve()
    if output.exists():
        shutil.rmtree(output)
    output.mkdir(parents=True, exist_ok=True)

    for relative in INCLUDE_PATHS:
        copy_path(BASE_DIR / relative, output / relative)

    print(f"Release package created: {output}")
    if not args.no_archive:
        archive = Path(args.archive).resolve()
        archive.parent.mkdir(parents=True, exist_ok=True)
        if archive.exists():
            archive.unlink()
        with tarfile.open(archive, "w:gz") as tar:
            tar.add(output, arcname=output.name)
        print(f"Release archive created: {archive}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
