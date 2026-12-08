"""PostgreSQL (pgvector) Hybrid Search & Governance Repository + In-Memory Store.

Both stores enforce identical By-User ACL (`allowed_principals`) and `sensitivity`
pre-filtering BEFORE ranking, and compute Reciprocal Rank Fusion (RRF) over dense
vector similarity + keyword relevance.
"""

from __future__ import annotations

import json
import math
import re
from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Any

from .auth import UserPrincipal


@dataclass
class ChunkRecord:
    chunk_id: str
    doc_id: str
    index_namespace: str  # docs | confluence_docs | ops_events | db_operations
    project: str
    module: str
    source_type: str
    sensitivity: str
    allowed_principals: list[str]
    source_path: str
    content: str
    embedding: list[float]
    metadata: dict[str, Any] = field(default_factory=dict)


@dataclass
class SearchHit:
    chunk_id: str
    doc_id: str
    index_namespace: str
    project: str
    module: str
    source_type: str
    sensitivity: str
    source_path: str
    content: str
    metadata: dict[str, Any]
    rrf_score: float
    vector_score: float = 0.0
    keyword_score: float = 0.0

    def to_dict(self) -> dict[str, Any]:
        return {
            "chunk_id": self.chunk_id,
            "doc_id": self.doc_id,
            "index_namespace": self.index_namespace,
            "project": self.project,
            "module": self.module,
            "source_type": self.source_type,
            "sensitivity": self.sensitivity,
            "source_path": self.source_path,
            "content": self.content,
            "metadata": self.metadata,
            "rrf_score": round(self.rrf_score, 6),
            "vector_score": round(self.vector_score, 4),
            "keyword_score": round(self.keyword_score, 4),
        }


def _tokenize_for_keyword(text: str) -> list[str]:
    # Support both ASCII words/identifiers and CJK bigrams/characters
    lowered = text.lower()
    ascii_tokens = re.findall(r"[a-z0-9_.-]+", lowered)
    cjk_chars = re.findall(r"[\u4e00-\u9fff]", lowered)
    cjk_bigrams = [cjk_chars[i] + cjk_chars[i + 1] for i in range(len(cjk_chars) - 1)]
    return ascii_tokens + cjk_chars + cjk_bigrams


def _cosine_similarity(vec_a: list[float], vec_b: list[float]) -> float:
    if not vec_a or not vec_b or len(vec_a) != len(vec_b):
        return 0.0
    dot = sum(a * b for a, b in zip(vec_a, vec_b))
    norm_a = math.sqrt(sum(a * a for a in vec_a))
    norm_b = math.sqrt(sum(b * b for b in vec_b))
    if norm_a == 0.0 or norm_b == 0.0:
        return 0.0
    return dot / (norm_a * norm_b)


class InMemoryHybridStore:
    """Zero-Docker in-memory Hybrid Search + ACL store with identical semantics to PgVectorStore."""

    def __init__(self, rrf_k: int = 60) -> None:
        self.rrf_k = rrf_k
        self._chunks: dict[str, ChunkRecord] = {}
        self._sync_state: dict[str, dict[str, Any]] = {}

    def delete_by_doc_id(self, doc_id: str) -> int:
        to_delete = [cid for cid, rec in self._chunks.items() if rec.doc_id == doc_id]
        for cid in to_delete:
            del self._chunks[cid]
        return len(to_delete)

    def upsert_chunks(self, chunks: list[ChunkRecord]) -> int:
        for rec in chunks:
            self._chunks[rec.chunk_id] = rec
        return len(chunks)

    def get_sync_state(self, source_name: str) -> dict[str, Any] | None:
        return self._sync_state.get(source_name)

    def upsert_sync_state(
        self,
        source_name: str,
        synced_doc_count: int,
        last_cursor: str | None = None,
        metadata: dict[str, Any] | None = None,
    ) -> None:
        self._sync_state[source_name] = {
            "source_name": source_name,
            "last_synced_at": datetime.now(timezone.utc).isoformat(),
            "last_cursor": last_cursor,
            "synced_doc_count": synced_doc_count,
            "metadata": metadata or {},
        }

    def fetch_by_doc_id(self, doc_id: str, principal: UserPrincipal) -> list[SearchHit]:
        hits: list[SearchHit] = []
        for rec in self._chunks.values():
            if rec.doc_id != doc_id:
                continue
            if not principal.can_access(rec.allowed_principals, rec.sensitivity):
                continue
            hits.append(
                SearchHit(
                    chunk_id=rec.chunk_id,
                    doc_id=rec.doc_id,
                    index_namespace=rec.index_namespace,
                    project=rec.project,
                    module=rec.module,
                    source_type=rec.source_type,
                    sensitivity=rec.sensitivity,
                    source_path=rec.source_path,
                    content=rec.content,
                    metadata=rec.metadata,
                    rrf_score=1.0,
                )
            )
        hits.sort(key=lambda h: h.chunk_id)
        return hits

    def hybrid_search(
        self,
        *,
        query: str,
        query_embedding: list[float],
        principal: UserPrincipal,
        namespaces: list[str] | None = None,
        module: str | None = None,
        project: str | None = None,
        source_types: list[str] | None = None,
        top_k: int = 5,
    ) -> list[SearchHit]:
        # 1. Mandatory pre-filter (By-User ACL + sensitivity + metadata filters)
        candidates: list[ChunkRecord] = []
        for rec in self._chunks.values():
            if not principal.can_access(rec.allowed_principals, rec.sensitivity):
                continue
            if namespaces and rec.index_namespace not in namespaces:
                continue
            if module and rec.module.lower() != module.lower():
                continue
            if project and rec.project.lower() != project.lower():
                continue
            if source_types and rec.source_type not in source_types:
                continue
            candidates.append(rec)

        if not candidates:
            return []

        # 2. Vector ranking
        vec_scored = [
            (rec.chunk_id, _cosine_similarity(query_embedding, rec.embedding))
            for rec in candidates
        ]
        vec_scored.sort(key=lambda pair: pair[1], reverse=True)
        vec_rank = {cid: idx + 1 for idx, (cid, _) in enumerate(vec_scored[:20])}
        vec_score_map = dict(vec_scored)

        # 3. Keyword ranking
        q_tokens = set(_tokenize_for_keyword(query))
        kw_scored: list[tuple[str, float]] = []
        for rec in candidates:
            doc_tokens = set(_tokenize_for_keyword(f"{rec.doc_id} {rec.module} {rec.content}"))
            overlap = len(q_tokens & doc_tokens)
            kw_score = overlap / max(len(q_tokens), 1)
            if kw_score > 0:
                kw_scored.append((rec.chunk_id, kw_score))
        kw_scored.sort(key=lambda pair: pair[1], reverse=True)
        kw_rank = {cid: idx + 1 for idx, (cid, _) in enumerate(kw_scored[:20])}
        kw_score_map = dict(kw_scored)

        # 4. RRF fusion
        by_id = {rec.chunk_id: rec for rec in candidates}
        fused: list[SearchHit] = []
        for cid in set(vec_rank.keys()) | set(kw_rank.keys()):
            score = 0.0
            if cid in vec_rank:
                score += 1.0 / (self.rrf_k + vec_rank[cid])
            if cid in kw_rank:
                score += 1.0 / (self.rrf_k + kw_rank[cid])
            rec = by_id[cid]
            fused.append(
                SearchHit(
                    chunk_id=rec.chunk_id,
                    doc_id=rec.doc_id,
                    index_namespace=rec.index_namespace,
                    project=rec.project,
                    module=rec.module,
                    source_type=rec.source_type,
                    sensitivity=rec.sensitivity,
                    source_path=rec.source_path,
                    content=rec.content,
                    metadata=rec.metadata,
                    rrf_score=score,
                    vector_score=vec_score_map.get(cid, 0.0),
                    keyword_score=kw_score_map.get(cid, 0.0),
                )
            )
        fused.sort(key=lambda h: h.rrf_score, reverse=True)
        return fused[:top_k]


class PgVectorStore:
    """PostgreSQL + pgvector Hybrid Search store with mandatory By-User ACL pre-filtering."""

    def __init__(self, database_url: str, rrf_k: int = 60) -> None:
        self.database_url = database_url
        self.rrf_k = rrf_k

    def _connect(self):
        import psycopg  # type: ignore

        return psycopg.connect(self.database_url)

    @staticmethod
    def _vector_literal(vec: list[float]) -> str:
        return "[" + ",".join(f"{v:.6f}" for v in vec) + "]"

    def health_check(self) -> bool:
        with self._connect() as conn, conn.cursor() as cur:
            cur.execute("SELECT 1;")
            return cur.fetchone() == (1,)

    def delete_by_doc_id(self, doc_id: str) -> int:
        with self._connect() as conn, conn.cursor() as cur:
            cur.execute("DELETE FROM rag_chunks WHERE doc_id = %s;", (doc_id,))
            deleted = cur.rowcount
            conn.commit()
            return deleted

    def upsert_chunks(self, chunks: list[ChunkRecord]) -> int:
        if not chunks:
            return 0
        sql = """
        INSERT INTO rag_chunks (
            chunk_id, doc_id, index_namespace, project, module, source_type,
            sensitivity, allowed_principals, source_path, content, metadata,
            embedding, updated_at
        ) VALUES (
            %s, %s, %s, %s, %s, %s,
            %s, %s::text[], %s, %s, %s::jsonb,
            %s::vector, now()
        )
        ON CONFLICT (chunk_id) DO UPDATE SET
            doc_id = EXCLUDED.doc_id,
            index_namespace = EXCLUDED.index_namespace,
            project = EXCLUDED.project,
            module = EXCLUDED.module,
            source_type = EXCLUDED.source_type,
            sensitivity = EXCLUDED.sensitivity,
            allowed_principals = EXCLUDED.allowed_principals,
            source_path = EXCLUDED.source_path,
            content = EXCLUDED.content,
            metadata = EXCLUDED.metadata,
            embedding = EXCLUDED.embedding,
            updated_at = now();
        """
        with self._connect() as conn, conn.cursor() as cur:
            for rec in chunks:
                cur.execute(
                    sql,
                    (
                        rec.chunk_id,
                        rec.doc_id,
                        rec.index_namespace,
                        rec.project,
                        rec.module,
                        rec.source_type,
                        rec.sensitivity,
                        [p.lower() for p in rec.allowed_principals],
                        rec.source_path,
                        rec.content,
                        json.dumps(rec.metadata, ensure_ascii=False),
                        self._vector_literal(rec.embedding),
                    ),
                )
            conn.commit()
        return len(chunks)

    def get_sync_state(self, source_name: str) -> dict[str, Any] | None:
        sql = """
        SELECT source_name, last_synced_at, last_cursor, synced_doc_count, metadata
        FROM rag_sync_state
        WHERE source_name = %s;
        """
        with self._connect() as conn, conn.cursor() as cur:
            cur.execute(sql, (source_name,))
            row = cur.fetchone()
            if not row:
                return None
            return {
                "source_name": row[0],
                "last_synced_at": row[1].isoformat() if row[1] else None,
                "last_cursor": row[2],
                "synced_doc_count": row[3],
                "metadata": row[4] or {},
            }

    def upsert_sync_state(
        self,
        source_name: str,
        synced_doc_count: int,
        last_cursor: str | None = None,
        metadata: dict[str, Any] | None = None,
    ) -> None:
        sql = """
        INSERT INTO rag_sync_state (
            source_name, last_synced_at, last_cursor, synced_doc_count, metadata, updated_at
        ) VALUES (%s, now(), %s, %s, %s::jsonb, now())
        ON CONFLICT (source_name) DO UPDATE SET
            last_synced_at = now(),
            last_cursor = EXCLUDED.last_cursor,
            synced_doc_count = EXCLUDED.synced_doc_count,
            metadata = EXCLUDED.metadata,
            updated_at = now();
        """
        with self._connect() as conn, conn.cursor() as cur:
            cur.execute(
                sql,
                (
                    source_name,
                    last_cursor,
                    synced_doc_count,
                    json.dumps(metadata or {}, ensure_ascii=False),
                ),
            )
            conn.commit()

    def fetch_by_doc_id(self, doc_id: str, principal: UserPrincipal) -> list[SearchHit]:
        sql = """
        SELECT chunk_id, doc_id, index_namespace, project, module, source_type,
               sensitivity, source_path, content, metadata
        FROM rag_chunks
        WHERE doc_id = %s
          AND allowed_principals && %s::text[]
          AND sensitivity = ANY(%s::text[])
        ORDER BY chunk_id ASC;
        """
        with self._connect() as conn, conn.cursor() as cur:
            cur.execute(
                sql,
                (
                    doc_id,
                    list(principal.allowed_principals),
                    list(principal.allowed_sensitivities),
                ),
            )
            return [
                SearchHit(
                    chunk_id=r[0],
                    doc_id=r[1],
                    index_namespace=r[2],
                    project=r[3],
                    module=r[4],
                    source_type=r[5],
                    sensitivity=r[6],
                    source_path=r[7],
                    content=r[8],
                    metadata=r[9] or {},
                    rrf_score=1.0,
                )
                for r in cur.fetchall()
            ]

    def hybrid_search(
        self,
        *,
        query: str,
        query_embedding: list[float],
        principal: UserPrincipal,
        namespaces: list[str] | None = None,
        module: str | None = None,
        project: str | None = None,
        source_types: list[str] | None = None,
        top_k: int = 5,
    ) -> list[SearchHit]:
        filters = [
            "allowed_principals && %s::text[]",
            "sensitivity = ANY(%s::text[])",
        ]
        filter_params: list[Any] = [
            list(principal.allowed_principals),
            list(principal.allowed_sensitivities),
        ]
        if namespaces:
            filters.append("index_namespace = ANY(%s::text[])")
            filter_params.append(namespaces)
        if module:
            filters.append("lower(module) = lower(%s)")
            filter_params.append(module)
        if project:
            filters.append("lower(project) = lower(%s)")
            filter_params.append(project)
        if source_types:
            filters.append("source_type = ANY(%s::text[])")
            filter_params.append(source_types)

        where_clause = " AND ".join(filters)
        vec_lit = self._vector_literal(query_embedding)

        sql = f"""
        WITH filtered AS (
            SELECT chunk_id, doc_id, index_namespace, project, module, source_type,
                   sensitivity, source_path, content, metadata, embedding, tsv
            FROM rag_chunks
            WHERE {where_clause}
        ),
        vec_ranked AS (
            SELECT chunk_id,
                   1 - (embedding <=> %s::vector) AS vec_score,
                   ROW_NUMBER() OVER (ORDER BY embedding <=> %s::vector ASC) AS vec_rank
            FROM filtered
            ORDER BY embedding <=> %s::vector ASC
            LIMIT 20
        ),
        kw_ranked AS (
            SELECT chunk_id,
                   GREATEST(
                       ts_rank_cd(tsv, plainto_tsquery('simple', %s)),
                       similarity(content, %s)
                   ) AS kw_score,
                   ROW_NUMBER() OVER (
                       ORDER BY GREATEST(
                           ts_rank_cd(tsv, plainto_tsquery('simple', %s)),
                           similarity(content, %s)
                       ) DESC
                   ) AS kw_rank
            FROM filtered
            WHERE tsv @@ plainto_tsquery('simple', %s)
               OR content %% %s
               OR content ILIKE %s
            LIMIT 20
        ),
        fused AS (
            SELECT COALESCE(v.chunk_id, k.chunk_id) AS chunk_id,
                   COALESCE(1.0 / (%s + v.vec_rank), 0.0) +
                   COALESCE(1.0 / (%s + k.kw_rank), 0.0) AS rrf_score,
                   COALESCE(v.vec_score, 0.0) AS vec_score,
                   COALESCE(k.kw_score, 0.0) AS kw_score
            FROM vec_ranked v
            FULL OUTER JOIN kw_ranked k ON v.chunk_id = k.chunk_id
        )
        SELECT f.chunk_id, f.doc_id, f.index_namespace, f.project, f.module, f.source_type,
               f.sensitivity, f.source_path, f.content, f.metadata,
               fu.rrf_score, fu.vec_score, fu.kw_score
        FROM fused fu
        JOIN filtered f ON f.chunk_id = fu.chunk_id
        ORDER BY fu.rrf_score DESC
        LIMIT %s;
        """

        params = [
            *filter_params,
            vec_lit,
            vec_lit,
            vec_lit,
            query,
            query,
            query,
            query,
            query,
            query,
            f"%{query}%",
            self.rrf_k,
            self.rrf_k,
            top_k,
        ]
        with self._connect() as conn, conn.cursor() as cur:
            cur.execute(sql, params)
            return [
                SearchHit(
                    chunk_id=r[0],
                    doc_id=r[1],
                    index_namespace=r[2],
                    project=r[3],
                    module=r[4],
                    source_type=r[5],
                    sensitivity=r[6],
                    source_path=r[7],
                    content=r[8],
                    metadata=r[9] or {},
                    rrf_score=float(r[10]),
                    vector_score=float(r[11]),
                    keyword_score=float(r[12]),
                )
                for r in cur.fetchall()
            ]
