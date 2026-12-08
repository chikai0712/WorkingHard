#!/usr/bin/env python3
"""Ingest Repo docs, DB Automation summaries, and Confluence pages into pgvector.

Supports:
- Real OpenAI-compatible / Ollama Embedding API OR deterministic Mock embeddings.
- Real PostgreSQL (`pgvector`) upsert OR `--dry-run` local JSON verification without Docker.
- Incremental Confluence sync tracked in `rag_sync_state`.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import math
import re
import sys
from pathlib import Path
from typing import Any

# Allow running directly as `python3 agentic/ingest_to_pgvector.py`
if __package__ in (None, ""):
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from agentic.config import AI_RAG_DIR, DB_AI_RAG_DIR, Settings
from agentic.confluence_connector import ConfluenceConnector, sanitize_confluence_text
from agentic.db import ChunkRecord, InMemoryHybridStore, PgVectorStore


def deterministic_mock_embedding(text: str, dim: int = 1536) -> list[float]:
    """Token-hashed L2-normalized embedding for realistic offline cosine similarity."""
    vec = [0.0] * dim
    lowered = text.lower()
    tokens = re.findall(r"[a-z0-9_.-]+|[\u4e00-\u9fff]", lowered)
    # Add CJK bigrams for Chinese semantic overlap
    cjk = re.findall(r"[\u4e00-\u9fff]", lowered)
    tokens.extend(cjk[i] + cjk[i + 1] for i in range(len(cjk) - 1))

    if not tokens:
        vec[0] = 1.0
        return vec

    for tok in tokens:
        digest = hashlib.sha256(tok.encode("utf-8")).digest()
        idx = int.from_bytes(digest[:4], "big") % dim
        sign = 1.0 if (digest[4] & 1) == 0 else -1.0
        vec[idx] += sign

    norm = math.sqrt(sum(v * v for v in vec)) or 1.0
    return [round(v / norm, 6) for v in vec]


def embed_texts(texts: list[str], settings: Settings) -> list[list[float]]:
    if not texts:
        return []
    if settings.embedding_provider == "mock":
        return [deterministic_mock_embedding(t, settings.embedding_dim) for t in texts]

    from openai import OpenAI  # type: ignore

    client = OpenAI(
        api_key=settings.embedding_api_key or "ollama",
        base_url=settings.embedding_api_base_url,
    )
    vectors: list[list[float]] = []
    batch_size = 64
    for start in range(0, len(texts), batch_size):
        batch = texts[start : start + batch_size]
        resp = client.embeddings.create(model=settings.embedding_model, input=batch)
        vectors.extend(item.embedding for item in resp.data)
    return vectors


def load_repo_doc_chunks(settings: Settings) -> list[dict[str, Any]]:
    chunk_file = AI_RAG_DIR / "examples" / "chunked-records.example.json"
    if not chunk_file.exists():
        return []
    raw_records = json.loads(chunk_file.read_text(encoding="utf-8"))
    out: list[dict[str, Any]] = []
    for rec in raw_records:
        sensitivity = str(rec.get("sensitivity", "internal")).lower()
        principals = ["public"] if sensitivity == "public" else [
            "group:sre@company.com",
            "group:dba@company.com",
        ]
        out.append(
            {
                "chunk_id": rec["chunk_id"],
                "doc_id": rec["doc_id"],
                "index_namespace": "docs",
                "project": rec.get("project", "06-DevTools"),
                "module": rec.get("module", "automation"),
                "source_type": rec.get("source_type", "runbook"),
                "sensitivity": sensitivity,
                "allowed_principals": principals,
                "source_path": rec.get("path", rec["doc_id"]),
                "content": sanitize_confluence_text(rec.get("text", "")),
                "metadata": {
                    "chunk_strategy": rec.get("chunk_strategy", "heading-based"),
                    "source_origin": "repo_docs",
                },
            }
        )
    return out


def load_db_summary_chunks(settings: Settings) -> list[dict[str, Any]]:
    candidates = [
        DB_AI_RAG_DIR / "db-summary-dataset.latest-scoped.example.json",
        DB_AI_RAG_DIR / "db-summary-dataset.with-evidence.example.json",
        DB_AI_RAG_DIR / "db-summary-dataset.example.json",
    ]
    dataset_file = next((p for p in candidates if p.exists()), None)
    if not dataset_file:
        return []
    items = json.loads(dataset_file.read_text(encoding="utf-8"))
    out: list[dict[str, Any]] = []
    for idx, item in enumerate(items):
        payload = item.get("summary", {}) or {}
        module = str(item.get("module", "db-ops"))
        event_id = str(item.get("event_id", f"db-event-{idx}"))
        record_type = str(item.get("record_type", "summary"))
        text_parts = [
            f"[DB-Automation > {module} > {record_type}]",
            str(payload.get("summary", "")),
        ]
        for key in ("status", "severity", "risk_level", "stage", "backup_type", "restore_target"):
            if payload.get(key):
                text_parts.append(f"{key}: {payload[key]}")
        for list_key in ("possible_causes", "recommended_checks", "affected_targets"):
            vals = payload.get(list_key)
            if isinstance(vals, list) and vals:
                text_parts.append(f"{list_key}: " + "; ".join(str(v) for v in vals))

        out.append(
            {
                "chunk_id": f"db-{event_id}#{idx}",
                "doc_id": f"db-{module}-{event_id}",
                "index_namespace": "db_operations",
                "project": "08-Database/DB-Automation",
                "module": module,
                "source_type": record_type,
                "sensitivity": "internal",
                "allowed_principals": ["group:dba@company.com", "group:sre@company.com"],
                "source_path": str(item.get("source_file", dataset_file.name)),
                "content": sanitize_confluence_text("\n".join(p for p in text_parts if p)),
                "metadata": {
                    "event_id": event_id,
                    "record_type": record_type,
                    "schema_file": item.get("schema_file"),
                    "source_origin": "db_automation",
                },
            }
        )
    return out


def ingest_all(
    *,
    settings: Settings,
    store: PgVectorStore | InMemoryHybridStore,
    sources: list[str],
    full_sync: bool = False,
) -> dict[str, Any]:
    stats: dict[str, Any] = {"sources": {}, "total_chunks_upserted": 0}
    connector = ConfluenceConnector(settings)

    def _embed_and_upsert(raw_chunks: list[dict[str, Any]], delete_doc_ids: set[str] | None = None) -> int:
        if delete_doc_ids:
            for doc_id in delete_doc_ids:
                store.delete_by_doc_id(doc_id)
        if not raw_chunks:
            return 0
        vectors = embed_texts([c["content"] for c in raw_chunks], settings)
        records = [
            ChunkRecord(
                chunk_id=c["chunk_id"],
                doc_id=c["doc_id"],
                index_namespace=c["index_namespace"],
                project=c["project"],
                module=c["module"],
                source_type=c["source_type"],
                sensitivity=c["sensitivity"],
                allowed_principals=c["allowed_principals"],
                source_path=c["source_path"],
                content=c["content"],
                embedding=vec,
                metadata=c.get("metadata", {}),
            )
            for c, vec in zip(raw_chunks, vectors)
        ]
        return store.upsert_chunks(records)

    if "repo" in sources:
        repo_chunks = load_repo_doc_chunks(settings)
        count = _embed_and_upsert(repo_chunks, delete_doc_ids={c["doc_id"] for c in repo_chunks})
        store.upsert_sync_state("repo:docs", synced_doc_count=len({c["doc_id"] for c in repo_chunks}))
        stats["sources"]["repo"] = {"chunks": count}
        stats["total_chunks_upserted"] += count

    if "db" in sources:
        db_chunks = load_db_summary_chunks(settings)
        count = _embed_and_upsert(db_chunks, delete_doc_ids={c["doc_id"] for c in db_chunks})
        store.upsert_sync_state(
            "db:summaries", synced_doc_count=len({c["doc_id"] for c in db_chunks})
        )
        stats["sources"]["db"] = {"chunks": count}
        stats["total_chunks_upserted"] += count

    if "confluence" in sources:
        conf_stats: dict[str, Any] = {}
        for space_key in settings.confluence_allowed_spaces:
            source_name = f"confluence:{space_key.upper()}"
            sync_state = None if full_sync else store.get_sync_state(source_name)
            since_iso = sync_state.get("last_synced_at") if sync_state else None

            pages = connector.fetch_pages_for_space(space_key, since_iso=since_iso)
            space_chunks: list[dict[str, Any]] = []
            doc_ids: set[str] = set()
            for page in pages:
                doc_ids.add(page.doc_id)
                space_chunks.extend(connector.page_to_normalized_chunks(page))

            count = _embed_and_upsert(space_chunks, delete_doc_ids=doc_ids)
            store.upsert_sync_state(
                source_name,
                synced_doc_count=len(pages),
                metadata={"space_key": space_key.upper(), "chunks": count},
            )
            conf_stats[space_key.upper()] = {"pages": len(pages), "chunks": count}
            stats["total_chunks_upserted"] += count
        stats["sources"]["confluence"] = conf_stats

    return stats


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Ingest Repo/DB/Confluence knowledge into pgvector")
    parser.add_argument(
        "--source",
        choices=["all", "repo", "db", "confluence"],
        default="all",
        help="Knowledge source to ingest",
    )
    parser.add_argument(
        "--full-sync",
        action="store_true",
        help="Ignore incremental sync watermark and re-sync all allowed Confluence pages",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Run against InMemoryHybridStore without requiring a live PostgreSQL instance",
    )
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    settings = Settings.from_env()
    sources = ["repo", "db", "confluence"] if args.source == "all" else [args.source]
    store: PgVectorStore | InMemoryHybridStore = (
        InMemoryHybridStore(rrf_k=settings.rrf_k)
        if args.dry_run
        else PgVectorStore(settings.database_url, rrf_k=settings.rrf_k)
    )
    summary = ingest_all(settings=settings, store=store, sources=sources, full_sync=args.full_sync)
    print(json.dumps(summary, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
