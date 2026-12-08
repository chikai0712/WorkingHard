"""Confluence Connector (Cloud / Data Center / Mock) for Agentic RAG.

Capabilities:
- Supports Confluence Cloud (Email + Scoped API Token), Data Center (PAT), and Mock mode.
- Enforces Space Allowlist and excluded labels (e.g. draft, do-not-index, secret).
- Converts Confluence Storage XHTML to structured Markdown (preserving headings, tables,
  code blocks, and info/warning macros).
- Prepends breadcrumb context `[Space > Parent > Page > Section]` to every chunk.
- Extracts Situation A By-User ACL (`allowed_principals`) from Page Restrictions + Space defaults.
- Sanitizes sensitive secrets/tokens before chunk emission.
- Provides TTL-cached `fetch_page_live()` with mandatory `UserPrincipal` access enforcement.
"""

from __future__ import annotations

import base64
import html
import json
import re
import time
import urllib.error
import urllib.parse
import urllib.request
from dataclasses import dataclass, field
from html.parser import HTMLParser
from typing import Any

from .auth import UserPrincipal, normalize_principal
from .config import Settings

TOKEN_PATTERN = re.compile(
    r"(?i)(token|password|passwd|secret|apikey|api_key|access_key)\s*[:=]\s*[^\s\"'`]+"
)
BEARER_PATTERN = re.compile(r"(?i)(Bearer\s+)[A-Za-z0-9._\-]{16,}")
PRIVATE_KEY_PATTERN = re.compile(
    r"-----BEGIN [A-Z ]*PRIVATE KEY-----[\s\S]*?-----END [A-Z ]*PRIVATE KEY-----"
)


def sanitize_confluence_text(text: str) -> str:
    cleaned = PRIVATE_KEY_PATTERN.sub("[REDACTED_PRIVATE_KEY]", text)
    cleaned = BEARER_PATTERN.sub(r"\1[REDACTED_TOKEN]", cleaned)
    cleaned = TOKEN_PATTERN.sub(r"\1=[REDACTED]", cleaned)
    return cleaned


class _ConfluenceStorageToMarkdown(HTMLParser):
    """Lightweight stdlib converter from Confluence Storage XHTML to readable Markdown."""

    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.out: list[str] = []
        self._in_table = False
        self._table_rows: list[list[str]] = []
        self._current_row: list[str] | None = None
        self._current_cell: list[str] | None = None
        self._in_code_macro = False
        self._code_buf: list[str] = []
        self._macro_stack: list[str] = []
        self._list_stack: list[str] = []

    def _emit(self, text: str) -> None:
        if self._in_code_macro:
            self._code_buf.append(text)
        elif self._current_cell is not None:
            self._current_cell.append(text)
        else:
            self.out.append(text)

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        t = tag.lower()
        attr_map = {k.lower(): (v or "") for k, v in attrs}

        if t == "ac:structured-macro":
            macro_name = attr_map.get("ac:name", "").lower()
            self._macro_stack.append(macro_name)
            if macro_name == "code":
                self._in_code_macro = True
                self._code_buf = []
            elif macro_name in ("info", "note", "warning", "tip"):
                self._emit(f"\n> **[{macro_name.upper()}]** ")
        elif t in ("h1", "h2", "h3", "h4"):
            level = int(t[1])
            self._emit(f"\n\n{'#' * level} ")
        elif t == "p":
            self._emit("\n")
        elif t == "br":
            self._emit("\n")
        elif t == "ul":
            self._list_stack.append("ul")
            self._emit("\n")
        elif t == "ol":
            self._list_stack.append("ol")
            self._emit("\n")
        elif t == "li":
            prefix = "- " if (not self._list_stack or self._list_stack[-1] == "ul") else "1. "
            self._emit(f"\n{prefix}")
        elif t == "code":
            if not self._in_code_macro:
                self._emit("`")
        elif t == "strong" or t == "b":
            self._emit("**")
        elif t == "table":
            self._in_table = True
            self._table_rows = []
        elif t == "tr" and self._in_table:
            self._current_row = []
        elif t in ("th", "td") and self._current_row is not None:
            self._current_cell = []

    def handle_endtag(self, tag: str) -> None:
        t = tag.lower()
        if t == "ac:structured-macro" and self._macro_stack:
            macro_name = self._macro_stack.pop()
            if macro_name == "code":
                self._in_code_macro = False
                code_text = "".join(self._code_buf).strip()
                self.out.append(f"\n```\n{code_text}\n```\n")
                self._code_buf = []
            elif macro_name in ("info", "note", "warning", "tip"):
                self._emit("\n")
        elif t in ("h1", "h2", "h3", "h4"):
            self._emit("\n")
        elif t == "p":
            self._emit("\n")
        elif t in ("ul", "ol") and self._list_stack:
            self._list_stack.pop()
            self._emit("\n")
        elif t == "code":
            if not self._in_code_macro:
                self._emit("`")
        elif t == "strong" or t == "b":
            self._emit("**")
        elif t in ("th", "td") and self._current_cell is not None and self._current_row is not None:
            cell_text = " ".join("".join(self._current_cell).split())
            self._current_row.append(cell_text.replace("|", "\\|"))
            self._current_cell = None
        elif t == "tr" and self._current_row is not None:
            if any(cell for cell in self._current_row):
                self._table_rows.append(self._current_row)
            self._current_row = None
        elif t == "table" and self._in_table:
            self._in_table = False
            if self._table_rows:
                col_count = max(len(r) for r in self._table_rows)
                md_lines = ["\n"]
                for idx, row in enumerate(self._table_rows):
                    padded = row + [""] * (col_count - len(row))
                    md_lines.append("| " + " | ".join(padded) + " |")
                    if idx == 0:
                        md_lines.append("| " + " | ".join(["---"] * col_count) + " |")
                md_lines.append("\n")
                self.out.append("\n".join(md_lines))
            self._table_rows = []

    def handle_data(self, data: str) -> None:
        if self._in_code_macro:
            self._code_buf.append(data)
        else:
            self._emit(data)


def storage_html_to_markdown(storage_html: str) -> str:
    # Unwrap CDATA inside ac:plain-text-body so HTMLParser captures code macro contents cleanly
    unwrapped = re.sub(
        r"<!\[CDATA\[([\s\S]*?)\]\]>",
        lambda m: html.escape(m.group(1)),
        storage_html,
    )
    parser = _ConfluenceStorageToMarkdown()
    parser.feed(unwrapped)
    text = "".join(parser.out)
    text = re.sub(r"\n{3,}", "\n\n", text)
    return text.strip()


@dataclass
class ConfluencePage:
    page_id: str
    space_key: str
    title: str
    version: int
    last_updated: str
    url: str
    ancestors: list[str]
    labels: list[str]
    storage_html: str
    restricted_users: list[str] = field(default_factory=list)
    restricted_groups: list[str] = field(default_factory=list)

    @property
    def doc_id(self) -> str:
        return f"confluence-{self.space_key.lower()}-{self.page_id}"

    @property
    def breadcrumb(self) -> str:
        parts = [self.space_key, *self.ancestors, self.title]
        return " > ".join(p for p in parts if p)


def split_markdown_by_headings(
    markdown: str,
    breadcrumb: str,
    max_chunk_chars: int = 1200,
) -> list[dict[str, str]]:
    """Heading-aware chunker that prefixes every chunk with its full breadcrumb path."""
    sections: list[tuple[str, list[str]]] = []
    current_heading = "Overview"
    current_lines: list[str] = []

    for line in markdown.splitlines():
        heading_match = re.match(r"^(#{1,4})\s+(.+)$", line.strip())
        if heading_match:
            if current_lines:
                sections.append((current_heading, current_lines))
            current_heading = heading_match.group(2).strip()
            current_lines = [line]
        else:
            current_lines.append(line)
    if current_lines:
        sections.append((current_heading, current_lines))

    chunks: list[dict[str, str]] = []
    for heading, lines in sections:
        body = "\n".join(lines).strip()
        if not body:
            continue
        full_breadcrumb = f"{breadcrumb} > {heading}"
        prefix = f"[{full_breadcrumb}]\n"

        if len(body) <= max_chunk_chars:
            chunks.append({"heading": heading, "breadcrumb": full_breadcrumb, "text": prefix + body})
        else:
            # Split long sections by paragraph boundaries while keeping the breadcrumb header
            paragraphs = body.split("\n\n")
            buf: list[str] = []
            buf_len = 0
            for para in paragraphs:
                if buf and buf_len + len(para) > max_chunk_chars:
                    chunks.append(
                        {
                            "heading": heading,
                            "breadcrumb": full_breadcrumb,
                            "text": prefix + "\n\n".join(buf),
                        }
                    )
                    buf = [para]
                    buf_len = len(para)
                else:
                    buf.append(para)
                    buf_len += len(para) + 2
            if buf:
                chunks.append(
                    {
                        "heading": heading,
                        "breadcrumb": full_breadcrumb,
                        "text": prefix + "\n\n".join(buf),
                    }
                )
    return chunks


class ConfluenceConnector:
    """Confluence Cloud / Data Center / Mock connector with ACL & live TTL cache."""

    def __init__(self, settings: Settings) -> None:
        self.settings = settings
        self._page_cache: dict[str, tuple[float, dict[str, Any]]] = {}

    def _api_prefix(self) -> str:
        if self.settings.confluence_deployment_type == "cloud":
            return f"{self.settings.confluence_base_url}/wiki/rest/api"
        return f"{self.settings.confluence_base_url}/rest/api"

    def _auth_headers(self) -> dict[str, str]:
        headers = {"Accept": "application/json"}
        if self.settings.confluence_deployment_type == "cloud":
            raw = f"{self.settings.confluence_user_email}:{self.settings.confluence_api_token}".encode(
                "utf-8"
            )
            headers["Authorization"] = "Basic " + base64.b64encode(raw).decode("ascii")
        elif self.settings.confluence_deployment_type == "datacenter":
            headers["Authorization"] = f"Bearer {self.settings.confluence_pat}"
        return headers

    def _http_get_json(self, url: str) -> dict[str, Any]:
        req = urllib.request.Request(url, headers=self._auth_headers(), method="GET")
        try:
            with urllib.request.urlopen(req, timeout=20) as resp:
                return json.loads(resp.read().decode("utf-8"))
        except urllib.error.HTTPError as exc:
            body = exc.read().decode("utf-8", errors="replace")[:300]
            raise RuntimeError(f"Confluence API HTTP {exc.code} for {url}: {body}") from exc

    def _is_space_allowed(self, space_key: str) -> bool:
        allowed = {s.upper() for s in self.settings.confluence_allowed_spaces}
        return space_key.upper() in allowed

    def _has_excluded_label(self, labels: list[str]) -> bool:
        excluded = {lbl.lower() for lbl in self.settings.confluence_excluded_labels}
        return any(lbl.lower() in excluded for lbl in labels)

    def resolve_page_acl(self, page: ConfluencePage) -> tuple[str, list[str]]:
        """Map Confluence Space + Page Restrictions + Labels into (sensitivity, allowed_principals)."""
        lower_labels = {lbl.lower() for lbl in page.labels}
        restricted_labels = {lbl.lower() for lbl in self.settings.confluence_restricted_labels}

        principals: list[str] = []
        has_explicit_restriction = bool(page.restricted_users or page.restricted_groups)
        if has_explicit_restriction:
            for email in page.restricted_users:
                principals.append(normalize_principal("user", email))
            for grp in page.restricted_groups:
                principals.append(normalize_principal("group", grp))
        else:
            defaults = self.settings.confluence_space_default_principals.get(
                page.space_key.upper(),
                self.settings.confluence_space_default_principals.get(page.space_key, []),
            )
            if defaults:
                principals.extend(p.lower() for p in defaults)
            else:
                principals.append(normalize_principal("space", page.space_key))

        if "public" in lower_labels and not has_explicit_restriction:
            sensitivity = "public"
            principals.append("public")
        elif has_explicit_restriction or (lower_labels & restricted_labels):
            sensitivity = "restricted"
        else:
            sensitivity = "internal"

        unique_principals = list(dict.fromkeys(principals))
        return sensitivity, unique_principals

    def _parse_api_page(self, item: dict[str, Any]) -> ConfluencePage:
        space_key = str(item.get("space", {}).get("key", ""))
        page_id = str(item.get("id", ""))
        title = str(item.get("title", ""))
        version_obj = item.get("version", {}) or {}
        version = int(version_obj.get("number", 1))
        last_updated = str(version_obj.get("when", ""))

        links = item.get("_links", {}) or {}
        webui = str(links.get("webui", f"/spaces/{space_key}/pages/{page_id}"))
        if self.settings.confluence_deployment_type == "cloud":
            url = f"{self.settings.confluence_base_url}/wiki{webui}"
        else:
            url = f"{self.settings.confluence_base_url}{webui}"

        ancestors = [str(a.get("title", "")) for a in (item.get("ancestors") or []) if a.get("title")]
        label_results = (item.get("metadata", {}) or {}).get("labels", {}).get("results", []) or []
        labels = [str(lbl.get("name", "")) for lbl in label_results if lbl.get("name")]

        storage_html = str(
            ((item.get("body", {}) or {}).get("storage", {}) or {}).get("value", "")
        )

        read_res = (
            ((item.get("restrictions", {}) or {}).get("read", {}) or {}).get("restrictions", {}) or {}
        )
        restricted_users = [
            str(u.get("email") or u.get("username") or "")
            for u in ((read_res.get("user", {}) or {}).get("results", []) or [])
            if (u.get("email") or u.get("username"))
        ]
        restricted_groups = [
            str(g.get("name") or "")
            for g in ((read_res.get("group", {}) or {}).get("results", []) or [])
            if g.get("name")
        ]

        return ConfluencePage(
            page_id=page_id,
            space_key=space_key,
            title=title,
            version=version,
            last_updated=last_updated,
            url=url,
            ancestors=ancestors,
            labels=labels,
            storage_html=storage_html,
            restricted_users=restricted_users,
            restricted_groups=restricted_groups,
        )

    def _mock_pages(self) -> list[ConfluencePage]:
        base = self.settings.confluence_base_url
        return [
            ConfluencePage(
                page_id="10001",
                space_key="SRE",
                title="Kubernetes Pod OOMKilled 應變 Runbook",
                version=7,
                last_updated="2026-12-06T10:30:00Z",
                url=f"{base}/wiki/spaces/SRE/pages/10001",
                ancestors=["Runbooks", "Kubernetes"],
                labels=["runbook", "k8s", "oom"],
                storage_html="""
                <h1>事件判讀標準</h1>
                <p>當 Pod 出現 OOMKilled (Exit Code 137) 時，先確認是記憶體洩漏或 limit 設定過低。</p>
                <table>
                  <tr><th>症狀</th><th>檢查指令</th><th>建議動作</th></tr>
                  <tr><td>單一 Pod 突發 OOM</td><td>kubectl describe pod</td><td>檢查最近一次部署與 heap dump</td></tr>
                  <tr><td>多副本連續 OOM</td><td>kubectl top pods</td><td>暫停發布並評估回滾</td></tr>
                </table>
                <h2>安全注意事項</h2>
                <ac:structured-macro ac:name="warning"><p>範例除錯指令不可夾帶真實憑證，例如 api_key=sk-super-secret-demo-9999 會被自動脫敏。</p></ac:structured-macro>
                <ac:structured-macro ac:name="code"><ac:plain-text-body><![CDATA[kubectl get events --sort-by=.lastTimestamp -n prod]]></ac:plain-text-body></ac:structured-macro>
                """,
            ),
            ConfluencePage(
                page_id="20001",
                space_key="DBA",
                title="MySQL 主從切換與 Migration Precheck SOP",
                version=12,
                last_updated="2026-12-07T08:15:00Z",
                url=f"{base}/wiki/spaces/DBA/pages/20001",
                ancestors=["Database Operations", "Migration"],
                labels=["runbook", "mysql", "migration", "restricted"],
                restricted_groups=["dba@company.com"],
                storage_html="""
                <h1>Precheck 必檢項目</h1>
                <p>執行 schema migration 前必須通過主從延遲、鎖表風險與備份驗證三道閘門。</p>
                <table>
                  <tr><th>檢查項</th><th>門檻</th><th>失敗處置</th></tr>
                  <tr><td>Seconds_Behind_Master</td><td>&lt; 5 秒</td><td>HOLD，禁止執行 DDL</td></tr>
                  <tr><td>最新 Backup Verify</td><td>24 小時內 PASS</td><td>先補跑 verify_backup.sh</td></tr>
                </table>
                <h2>Rollback 原則</h2>
                <p>若 postcheck 驗證失敗，依 rollback-guidelines 立即停損並通知值班 DBA 主管。</p>
                """,
            ),
            ConfluencePage(
                page_id="20002",
                space_key="DBA",
                title="未定稿：2027 新資料庫壓測草稿",
                version=1,
                last_updated="2026-12-07T09:00:00Z",
                url=f"{base}/wiki/spaces/DBA/pages/20002",
                ancestors=["Drafts"],
                labels=["draft"],
                storage_html="<p>這份草稿不應該被索引進向量庫。</p>",
            ),
            ConfluencePage(
                page_id="90001",
                space_key="HR",
                title="薪資級距與績效獎金表",
                version=3,
                last_updated="2026-12-01T00:00:00Z",
                url=f"{base}/wiki/spaces/HR/pages/90001",
                ancestors=["Confidential"],
                labels=["confidential"],
                storage_html="<p>非白名單 Space，絕不可被同步。</p>",
            ),
        ]

    def fetch_pages_for_space(
        self,
        space_key: str,
        *,
        since_iso: str | None = None,
        limit_per_page: int = 25,
    ) -> list[ConfluencePage]:
        if not self._is_space_allowed(space_key):
            raise PermissionError(f"Confluence space '{space_key}' is not in CONFLUENCE_ALLOWED_SPACES")

        if self.settings.confluence_deployment_type == "mock":
            pages = [p for p in self._mock_pages() if p.space_key.upper() == space_key.upper()]
            return [p for p in pages if not self._has_excluded_label(p.labels)]

        cql_parts = [f'space="{space_key}"', "type=page"]
        if since_iso:
            # Confluence CQL expects YYYY-MM-DD HH:mm
            cql_ts = since_iso[:16].replace("T", " ")
            cql_parts.append(f'lastModified >= "{cql_ts}"')
        cql = " AND ".join(cql_parts)
        expand = (
            "body.storage,version,ancestors,metadata.labels,"
            "restrictions.read.restrictions.user,restrictions.read.restrictions.group"
        )

        collected: list[ConfluencePage] = []
        start = 0
        while True:
            qs = urllib.parse.urlencode(
                {"cql": cql, "expand": expand, "limit": limit_per_page, "start": start}
            )
            url = f"{self._api_prefix()}/content/search?{qs}"
            payload = self._http_get_json(url)
            results = payload.get("results", []) or []
            for item in results:
                page = self._parse_api_page(item)
                if not self._has_excluded_label(page.labels):
                    collected.append(page)
            if len(results) < limit_per_page:
                break
            start += limit_per_page
        return collected

    def page_to_normalized_chunks(self, page: ConfluencePage) -> list[dict[str, Any]]:
        """Convert a ConfluencePage to sanitized, breadcrumb-enriched, ACL-tagged chunk dicts."""
        sensitivity, allowed_principals = self.resolve_page_acl(page)
        md = sanitize_confluence_text(storage_html_to_markdown(page.storage_html))
        raw_chunks = split_markdown_by_headings(md, page.breadcrumb)

        emitted: list[dict[str, Any]] = []
        for idx, ch in enumerate(raw_chunks):
            emitted.append(
                {
                    "chunk_id": f"{page.doc_id}#{idx}",
                    "doc_id": page.doc_id,
                    "index_namespace": "confluence_docs",
                    "project": f"confluence:{page.space_key.upper()}",
                    "module": page.space_key.upper(),
                    "source_type": "confluence_page",
                    "sensitivity": sensitivity,
                    "allowed_principals": allowed_principals,
                    "source_path": page.url,
                    "content": ch["text"],
                    "metadata": {
                        "space_key": page.space_key.upper(),
                        "page_id": page.page_id,
                        "page_title": page.title,
                        "page_version": page.version,
                        "last_updated": page.last_updated,
                        "labels": page.labels,
                        "breadcrumb": ch["breadcrumb"],
                        "section_heading": ch["heading"],
                    },
                }
            )
        return emitted

    def fetch_page_live(self, page_id: str, principal: UserPrincipal) -> dict[str, Any]:
        """Fetch latest Confluence page content (Parent-Document live tool) with TTL cache & ACL check."""
        now = time.time()
        cached = self._page_cache.get(page_id)
        if cached and cached[0] > now:
            page_record = cached[1]
        else:
            if self.settings.confluence_deployment_type == "mock":
                matched = [p for p in self._mock_pages() if p.page_id == str(page_id)]
                if not matched:
                    raise FileNotFoundError(f"Confluence page {page_id} not found")
                page = matched[0]
            else:
                expand = (
                    "body.storage,version,ancestors,space,metadata.labels,"
                    "restrictions.read.restrictions.user,restrictions.read.restrictions.group"
                )
                url = f"{self._api_prefix()}/content/{urllib.parse.quote(str(page_id))}?expand={expand}"
                page = self._parse_api_page(self._http_get_json(url))

            if not self._is_space_allowed(page.space_key):
                raise PermissionError(f"Space '{page.space_key}' is not allowlisted")
            if self._has_excluded_label(page.labels):
                raise PermissionError(f"Page '{page.page_id}' carries an excluded label")

            sensitivity, allowed_principals = self.resolve_page_acl(page)
            markdown = sanitize_confluence_text(storage_html_to_markdown(page.storage_html))
            page_record = {
                "page_id": page.page_id,
                "doc_id": page.doc_id,
                "space_key": page.space_key,
                "title": page.title,
                "version": page.version,
                "last_updated": page.last_updated,
                "url": page.url,
                "breadcrumb": page.breadcrumb,
                "labels": page.labels,
                "sensitivity": sensitivity,
                "allowed_principals": allowed_principals,
                "content": f"[{page.breadcrumb}]\n{markdown}",
            }
            self._page_cache[page_id] = (now + self.settings.page_cache_ttl_seconds, page_record)

        if not principal.can_access(page_record["allowed_principals"], page_record["sensitivity"]):
            raise PermissionError(
                f"User '{principal.email}' is not authorized to access Confluence page {page_id}"
            )

        return {k: v for k, v in page_record.items() if k != "allowed_principals"}
