#!/usr/bin/env python3
"""Import generated JSONL question-bank files into local ChromaDB."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Iterable

import chromadb


BASE_DIR = Path(__file__).resolve().parent.parent
QUESTION_BANK_DIR = BASE_DIR / "generated_question_bank"
PERSIST_DIR = BASE_DIR / "chroma_db"
COLLECTION_KNOWLEDGE = "knowledge_chunks"
COLLECTION_QUESTION = "question_bank"
EMBED_DIM = 8
BATCH_SIZE = 500


def iter_jsonl(path: Path) -> Iterable[tuple[int, dict]]:
    with path.open("r", encoding="utf-8") as file:
        for line_number, line in enumerate(file, start=1):
            raw = line.strip()
            if not raw:
                continue
            yield line_number, json.loads(raw)


def as_metadata(item: dict, *, category: str = "") -> dict:
    topic = item.get("topic") or item.get("keyword") or "General"
    difficulty = item.get("difficulty") or item.get("level") or "medium"
    tags = item.get("tags") or []
    if isinstance(tags, list):
        tags = ", ".join(str(tag) for tag in tags)

    return {
        "role": str(item.get("role") or ""),
        "role_label": str(item.get("role_label") or ""),
        "keyword": str(topic),
        "topic": str(topic),
        "level": str(difficulty),
        "difficulty": str(difficulty),
        "category": str(item.get("category") or category),
        "category_label": str(item.get("category_label") or ""),
        "tags": str(tags),
    }


def chunk_document(item: dict) -> str:
    parts = [
        f"知识点：{item.get('topic') or item.get('keyword') or 'General'}",
        f"内容：{item.get('content') or ''}",
    ]
    key_points = item.get("key_points") or []
    if key_points:
        parts.append("要点：" + "；".join(str(point) for point in key_points))
    related_topics = item.get("related_topics") or []
    if related_topics:
        parts.append("相关主题：" + "，".join(str(topic) for topic in related_topics))
    return "\n".join(parts)


def question_document(item: dict) -> str:
    parts = [str(item.get("question") or "")]
    reference_points = item.get("reference_points") or []
    if reference_points:
        parts.append("参考要点：" + "；".join(str(point) for point in reference_points))
    follow_up_angles = item.get("follow_up_angles") or []
    if follow_up_angles:
        parts.append("追问方向：" + "；".join(str(point) for point in follow_up_angles))
    return "\n".join(parts).strip()


def add_in_batches(collection, records: list[dict]) -> None:
    for start in range(0, len(records), BATCH_SIZE):
        batch = records[start : start + BATCH_SIZE]
        collection.add(
            ids=[record["id"] for record in batch],
            documents=[record["document"] for record in batch],
            metadatas=[record["metadata"] for record in batch],
            embeddings=[[0.0] * EMBED_DIM for _ in batch],
        )


def rebuild_collections(client) -> tuple:
    for name in (COLLECTION_KNOWLEDGE, COLLECTION_QUESTION):
        try:
            client.delete_collection(name)
        except Exception:
            pass
    return (
        client.get_or_create_collection(COLLECTION_KNOWLEDGE),
        client.get_or_create_collection(COLLECTION_QUESTION),
    )


def import_question_bank(*, rebuild: bool) -> dict:
    if not QUESTION_BANK_DIR.exists():
        raise FileNotFoundError(f"题库目录不存在：{QUESTION_BANK_DIR}")

    client = chromadb.PersistentClient(path=str(PERSIST_DIR))
    if rebuild:
        knowledge_collection, question_collection = rebuild_collections(client)
    else:
        knowledge_collection = client.get_or_create_collection(COLLECTION_KNOWLEDGE)
        question_collection = client.get_or_create_collection(COLLECTION_QUESTION)

    knowledge_records: list[dict] = []
    question_records: list[dict] = []

    for path in sorted(QUESTION_BANK_DIR.glob("*.jsonl")):
        is_chunk_file = path.name.endswith("_chunks.jsonl")
        for line_number, item in iter_jsonl(path):
            record_id = f"{path.stem}-{line_number}"
            if is_chunk_file:
                metadata = as_metadata(item, category=str(item.get("chunk_type") or "knowledge"))
                metadata["chunk_type"] = str(item.get("chunk_type") or "")
                knowledge_records.append(
                    {
                        "id": f"knowledge-{record_id}",
                        "document": chunk_document(item),
                        "metadata": metadata,
                    }
                )
            else:
                metadata = as_metadata(item)
                question_records.append(
                    {
                        "id": f"question-{record_id}",
                        "document": question_document(item),
                        "metadata": metadata,
                    }
                )

    if knowledge_records:
        add_in_batches(knowledge_collection, knowledge_records)
    if question_records:
        add_in_batches(question_collection, question_records)

    return {
        "knowledge_chunks": knowledge_collection.count(),
        "question_bank": question_collection.count(),
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="Import JSONL question bank into ChromaDB.")
    parser.add_argument("--rebuild", action="store_true", help="Delete existing collections before import.")
    args = parser.parse_args()

    stats = import_question_bank(rebuild=args.rebuild)
    print(json.dumps(stats, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
