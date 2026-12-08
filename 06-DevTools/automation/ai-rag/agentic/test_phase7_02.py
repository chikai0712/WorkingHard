#!/usr/bin/env python3
"""Verification tests for Phase 7-02 (Confluence connector + Google By-User ACL + Hybrid Search)."""

from __future__ import annotations

import sys
import unittest
from pathlib import Path

if __package__ in (None, ""):
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from agentic.auth import PrincipalResolver
from agentic.config import Settings
from agentic.confluence_connector import (
    ConfluenceConnector,
    sanitize_confluence_text,
    storage_html_to_markdown,
)
from agentic.db import InMemoryHybridStore
from agentic.ingest_to_pgvector import deterministic_mock_embedding, ingest_all


class Phase702VerificationTests(unittest.TestCase):
    def setUp(self) -> None:
        self.settings = Settings(
            llm_provider="mock",
            embedding_provider="mock",
            embedding_dim=128,
            confluence_deployment_type="mock",
            confluence_allowed_spaces=["SRE", "DBA"],
            auth_mode="dev_header",
        )
        self.store = InMemoryHybridStore(rrf_k=60)
        self.resolver = PrincipalResolver(self.settings)
        self.connector = ConfluenceConnector(self.settings)

    def test_storage_html_to_markdown_preserves_table_and_code(self) -> None:
        html_doc = """
        <h1>Title</h1>
        <table>
          <tr><th>ColA</th><th>ColB</th></tr>
          <tr><td>Val1</td><td>Val2</td></tr>
        </table>
        <ac:structured-macro ac:name="code"><ac:plain-text-body><![CDATA[SELECT 1;]]></ac:plain-text-body></ac:structured-macro>
        """
        md = storage_html_to_markdown(html_doc)
        self.assertIn("# Title", md)
        self.assertIn("| ColA | ColB |", md)
        self.assertIn("| --- | --- |", md)
        self.assertIn("| Val1 | Val2 |", md)
        self.assertIn("```\nSELECT 1;\n```", md)

    def test_secret_sanitization(self) -> None:
        raw = "Debug cmd: api_key=sk-secret-12345 and Bearer eyJhbGciOiJIUzI1NiJ9.abcdef"
        cleaned = sanitize_confluence_text(raw)
        self.assertNotIn("sk-secret-12345", cleaned)
        self.assertIn("api_key=[REDACTED]", cleaned)
        self.assertIn("Bearer [REDACTED_TOKEN]", cleaned)

    def test_confluence_space_allowlist_and_draft_exclusion(self) -> None:
        with self.assertRaises(PermissionError):
            self.connector.fetch_pages_for_space("HR")

        dba_pages = self.connector.fetch_pages_for_space("DBA")
        page_ids = [p.page_id for p in dba_pages]
        self.assertIn("20001", page_ids)
        self.assertNotIn("20002", page_ids)  # excluded by 'draft' label

    def test_ingest_and_google_by_user_acl_isolation(self) -> None:
        stats = ingest_all(
            settings=self.settings,
            store=self.store,
            sources=["repo", "db", "confluence"],
            full_sync=True,
        )
        self.assertGreater(stats["total_chunks_upserted"], 0)
        self.assertEqual(stats["sources"]["confluence"]["SRE"]["pages"], 1)
        self.assertEqual(stats["sources"]["confluence"]["DBA"]["pages"], 1)

        # Ensure secrets inside SRE Confluence page were redacted before indexing
        alice = self.resolver.resolve_from_dev_email("alice@company.com")  # SRE only
        bob = self.resolver.resolve_from_dev_email("bob@company.com")  # DBA only
        intern = self.resolver.resolve_from_dev_email("intern@company.com")  # public only

        q_oom = "Kubernetes Pod OOMKilled 應變"
        alice_oom_hits = self.store.hybrid_search(
            query=q_oom,
            query_embedding=deterministic_mock_embedding(q_oom, 128),
            principal=alice,
            namespaces=["confluence_docs"],
            top_k=5,
        )
        self.assertTrue(alice_oom_hits, "SRE user Alice should retrieve SRE OOM Runbook")
        self.assertTrue(any("confluence-sre-10001" == h.doc_id for h in alice_oom_hits))
        for hit in alice_oom_hits:
            self.assertNotIn("sk-super-secret-demo-9999", hit.content)

        # Bob (DBA) must NOT see SRE-only Confluence runbook, and Alice (SRE) must NOT see restricted DBA page
        q_dba = "MySQL Migration Precheck Seconds_Behind_Master"
        alice_dba_hits = self.store.hybrid_search(
            query=q_dba,
            query_embedding=deterministic_mock_embedding(q_dba, 128),
            principal=alice,
            namespaces=["confluence_docs"],
            top_k=5,
        )
        self.assertFalse(
            any(h.doc_id == "confluence-dba-20001" for h in alice_dba_hits),
            "SRE-only Alice must NOT retrieve restricted DBA Confluence page",
        )

        bob_dba_hits = self.store.hybrid_search(
            query=q_dba,
            query_embedding=deterministic_mock_embedding(q_dba, 128),
            principal=bob,
            namespaces=["confluence_docs"],
            top_k=5,
        )
        self.assertTrue(
            any(h.doc_id == "confluence-dba-20001" for h in bob_dba_hits),
            "DBA Bob should retrieve DBA Migration Precheck page",
        )

        # Intern (public only) must NOT retrieve internal/restricted Confluence pages
        intern_hits = self.store.hybrid_search(
            query=q_dba,
            query_embedding=deterministic_mock_embedding(q_dba, 128),
            principal=intern,
            namespaces=["confluence_docs"],
            top_k=5,
        )
        self.assertEqual(intern_hits, [])

    def test_live_confluence_page_fetch_enforces_acl(self) -> None:
        alice = self.resolver.resolve_from_dev_email("alice@company.com")
        bob = self.resolver.resolve_from_dev_email("bob@company.com")

        sre_page = self.connector.fetch_page_live("10001", alice)
        self.assertEqual(sre_page["page_id"], "10001")
        self.assertIn("| 症狀 | 檢查指令 | 建議動作 |", sre_page["content"])
        self.assertNotIn("sk-super-secret-demo-9999", sre_page["content"])

        with self.assertRaises(PermissionError):
            self.connector.fetch_page_live("20001", alice)

        dba_page = self.connector.fetch_page_live("20001", bob)
        self.assertEqual(dba_page["page_id"], "20001")
        self.assertIn("Seconds_Behind_Master", dba_page["content"])


if __name__ == "__main__":
    unittest.main(verbosity=2)
