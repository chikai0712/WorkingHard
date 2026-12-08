-- Agentic RAG Tier 1 / PoC PostgreSQL Schema
-- Requires pgvector/pgvector:pg16 (ARM64 & AMD64 native)

CREATE EXTENSION IF NOT EXISTS vector;
CREATE EXTENSION IF NOT EXISTS pg_trgm;

-- Main hybrid retrieval & governance table
CREATE TABLE IF NOT EXISTS rag_chunks (
    chunk_id TEXT PRIMARY KEY,
    doc_id TEXT NOT NULL,
    index_namespace TEXT NOT NULL,            -- docs | confluence_docs | ops_events | db_operations
    project TEXT NOT NULL,                    -- e.g. 06-DevTools | 08-Database/DB-Automation | confluence:SRE
    module TEXT NOT NULL,                     -- e.g. migration | backup-recovery | SRE | DBA
    source_type TEXT NOT NULL,                -- runbook | architecture | confluence_page | summary | evidence | checklist
    sensitivity TEXT NOT NULL DEFAULT 'internal', -- public | internal | restricted
    -- Situation A (Google Workspace By-User ACL):
    -- Entries follow normalized prefixes: 'public', 'user:<email>', 'group:<group_email_or_name>', 'space:<SPACE_KEY>'
    allowed_principals TEXT[] NOT NULL DEFAULT ARRAY['public']::text[],
    source_path TEXT NOT NULL,                -- Repo relative path or Confluence page URL
    content TEXT NOT NULL,
    metadata JSONB NOT NULL DEFAULT '{}'::jsonb,
    embedding vector(1536) NOT NULL,
    tsv tsvector GENERATED ALWAYS AS (
        to_tsvector(
            'simple',
            coalesce(doc_id, '') || ' ' ||
            coalesce(module, '') || ' ' ||
            coalesce(source_path, '') || ' ' ||
            coalesce(content, '')
        )
    ) STORED,
    updated_at TIMESTAMPTZ NOT NULL DEFAULT now()
);

-- Vector similarity index (HNSW cosine)
CREATE INDEX IF NOT EXISTS idx_rag_chunks_embedding_hnsw
    ON rag_chunks
    USING hnsw (embedding vector_cosine_ops)
    WITH (m = 16, ef_construction = 64);

-- Full-text & fuzzy keyword indexes (for exact error codes, identifiers, CJK/English terms)
CREATE INDEX IF NOT EXISTS idx_rag_chunks_tsv_gin
    ON rag_chunks
    USING gin (tsv);

CREATE INDEX IF NOT EXISTS idx_rag_chunks_content_trgm
    ON rag_chunks
    USING gin (content gin_trgm_ops);

-- Governance & By-User ACL pre-filter indexes
CREATE INDEX IF NOT EXISTS idx_rag_chunks_allowed_principals_gin
    ON rag_chunks
    USING gin (allowed_principals);

CREATE INDEX IF NOT EXISTS idx_rag_chunks_governance_btree
    ON rag_chunks (index_namespace, sensitivity, project, module);

CREATE INDEX IF NOT EXISTS idx_rag_chunks_doc_id
    ON rag_chunks (doc_id);

-- Incremental sync watermark table (Confluence Spaces, Repo docs, DB summaries)
CREATE TABLE IF NOT EXISTS rag_sync_state (
    source_name TEXT PRIMARY KEY,             -- e.g. confluence:SRE, confluence:DBA, repo:docs
    last_synced_at TIMESTAMPTZ,
    last_cursor TEXT,
    synced_doc_count INTEGER NOT NULL DEFAULT 0,
    metadata JSONB NOT NULL DEFAULT '{}'::jsonb,
    updated_at TIMESTAMPTZ NOT NULL DEFAULT now()
);
