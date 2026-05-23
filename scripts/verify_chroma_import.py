#!/usr/bin/env python3
"""Verify that ChromaDB contains the collections required by the app."""

from __future__ import annotations

import json
import sys
from pathlib import Path

import chromadb


BASE_DIR = Path(__file__).resolve().parent.parent
PERSIST_DIR = BASE_DIR / "chroma_db"
REQUIRED_COLLECTIONS = ("knowledge_chunks", "question_bank")


def main() -> int:
    client = chromadb.PersistentClient(path=str(PERSIST_DIR))
    stats = {}
    for name in REQUIRED_COLLECTIONS:
        collection = client.get_or_create_collection(name=name)
        stats[name] = collection.count()

    ready = all(count > 0 for count in stats.values())
    payload = {
        "ready": ready,
        "persist_dir": str(PERSIST_DIR),
        "collections": stats,
    }
    print(json.dumps(payload, ensure_ascii=False, indent=2))

    if not ready:
        print("题库未就绪，请运行：python3 scripts/ingest_question_bank.py --rebuild", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
