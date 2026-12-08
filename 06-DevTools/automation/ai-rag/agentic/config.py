"""Centralized configuration loader for the Tier 1 / M3 PoC Agentic RAG service."""

from __future__ import annotations

import json
import os
from dataclasses import dataclass, field
from pathlib import Path

AI_RAG_DIR = Path(__file__).resolve().parent.parent
WORKSPACE_ROOT = AI_RAG_DIR.parents[2]
DB_AI_RAG_DIR = WORKSPACE_ROOT / "08-Database/DB-Automation/ai-rag"


def load_dotenv_file(env_path: Path) -> None:
    """Minimal .env parser (does not override already-set OS environment variables)."""
    if not env_path.exists():
        return
    for raw_line in env_path.read_text(encoding="utf-8").splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        key = key.strip()
        value = value.strip()
        if len(value) >= 2 and value[0] == value[-1] and value[0] in ("'", '"'):
            value = value[1:-1]
        os.environ.setdefault(key, value)


def _csv_list(name: str, default: str = "") -> list[str]:
    raw = os.getenv(name, default)
    return [item.strip() for item in raw.split(",") if item.strip()]


def _json_dict(name: str, default: str = "{}") -> dict[str, list[str]]:
    raw = os.getenv(name, default)
    try:
        parsed = json.loads(raw)
        if isinstance(parsed, dict):
            return {
                str(k): [str(v) for v in vals] if isinstance(vals, list) else [str(vals)]
                for k, vals in parsed.items()
            }
    except json.JSONDecodeError:
        pass
    return {}


@dataclass(frozen=True)
class Settings:
    # Database
    database_url: str = "postgresql://rag_user:rag_dev_password_change_me@127.0.0.1:5432/agentic_rag"

    # Cache
    cache_backend: str = "memory"  # memory | redis
    redis_url: str = "redis://127.0.0.1:6379/0"
    page_cache_ttl_seconds: int = 300
    principal_cache_ttl_seconds: int = 600

    # LLM & Embedding
    llm_provider: str = "mock"  # mock | openai_compatible
    llm_api_base_url: str = "https://api.openai.com/v1"
    llm_api_key: str = ""
    llm_small_model: str = "gpt-4o-mini"
    llm_large_model: str = "gpt-4o"

    embedding_provider: str = "mock"  # mock | openai_compatible
    embedding_api_base_url: str = "https://api.openai.com/v1"
    embedding_api_key: str = ""
    embedding_model: str = "text-embedding-3-small"
    embedding_dim: int = 1536

    # Agentic guardrails
    agent_max_retries: int = 2
    agent_max_tool_calls: int = 6
    default_top_k: int = 5
    rrf_k: int = 60

    # Confluence
    confluence_deployment_type: str = "mock"  # mock | cloud | datacenter
    confluence_base_url: str = "https://example.atlassian.net"
    confluence_user_email: str = ""
    confluence_api_token: str = ""
    confluence_pat: str = ""
    confluence_allowed_spaces: list[str] = field(default_factory=lambda: ["SRE", "DBA"])
    confluence_excluded_labels: list[str] = field(
        default_factory=lambda: ["do-not-index", "draft", "secret"]
    )
    confluence_restricted_labels: list[str] = field(
        default_factory=lambda: ["restricted", "confidential"]
    )
    confluence_space_default_principals: dict[str, list[str]] = field(
        default_factory=lambda: {
            "SRE": ["group:sre@company.com"],
            "DBA": ["group:dba@company.com"],
        }
    )

    # Google Workspace By-User Auth (Situation A)
    auth_mode: str = "dev_header"  # dev_header | google_oidc
    google_oauth_client_id: str = ""
    google_service_account_file: str = ""
    google_admin_impersonate_email: str = ""
    google_workspace_domain: str = "company.com"
    dev_user_groups_file: str = "agentic/dev_user_groups.example.json"

    @property
    def dev_user_groups_path(self) -> Path:
        path = Path(self.dev_user_groups_file)
        return path if path.is_absolute() else AI_RAG_DIR / path

    @classmethod
    def from_env(cls, env_file: Path | None = None) -> "Settings":
        load_dotenv_file(env_file or (AI_RAG_DIR / ".env"))
        default_space_map = '{"SRE":["group:sre@company.com"],"DBA":["group:dba@company.com"]}'
        return cls(
            database_url=os.getenv(
                "DATABASE_URL",
                "postgresql://rag_user:rag_dev_password_change_me@127.0.0.1:5432/agentic_rag",
            ),
            cache_backend=os.getenv("CACHE_BACKEND", "memory").lower(),
            redis_url=os.getenv("REDIS_URL", "redis://127.0.0.1:6379/0"),
            page_cache_ttl_seconds=int(os.getenv("PAGE_CACHE_TTL_SECONDS", "300")),
            principal_cache_ttl_seconds=int(os.getenv("PRINCIPAL_CACHE_TTL_SECONDS", "600")),
            llm_provider=os.getenv("LLM_PROVIDER", "mock").lower(),
            llm_api_base_url=os.getenv("LLM_API_BASE_URL", "https://api.openai.com/v1"),
            llm_api_key=os.getenv("LLM_API_KEY", ""),
            llm_small_model=os.getenv("LLM_SMALL_MODEL", "gpt-4o-mini"),
            llm_large_model=os.getenv("LLM_LARGE_MODEL", "gpt-4o"),
            embedding_provider=os.getenv("EMBEDDING_PROVIDER", "mock").lower(),
            embedding_api_base_url=os.getenv("EMBEDDING_API_BASE_URL", "https://api.openai.com/v1"),
            embedding_api_key=os.getenv("EMBEDDING_API_KEY", ""),
            embedding_model=os.getenv("EMBEDDING_MODEL", "text-embedding-3-small"),
            embedding_dim=int(os.getenv("EMBEDDING_DIM", "1536")),
            agent_max_retries=int(os.getenv("AGENT_MAX_RETRIES", "2")),
            agent_max_tool_calls=int(os.getenv("AGENT_MAX_TOOL_CALLS", "6")),
            default_top_k=int(os.getenv("DEFAULT_TOP_K", "5")),
            rrf_k=int(os.getenv("RRF_K", "60")),
            confluence_deployment_type=os.getenv("CONFLUENCE_DEPLOYMENT_TYPE", "mock").lower(),
            confluence_base_url=os.getenv("CONFLUENCE_BASE_URL", "https://example.atlassian.net").rstrip("/"),
            confluence_user_email=os.getenv("CONFLUENCE_USER_EMAIL", ""),
            confluence_api_token=os.getenv("CONFLUENCE_API_TOKEN", ""),
            confluence_pat=os.getenv("CONFLUENCE_PAT", ""),
            confluence_allowed_spaces=_csv_list("CONFLUENCE_ALLOWED_SPACES", "SRE,DBA"),
            confluence_excluded_labels=[
                lbl.lower() for lbl in _csv_list("CONFLUENCE_EXCLUDED_LABELS", "do-not-index,draft,secret")
            ],
            confluence_restricted_labels=[
                lbl.lower() for lbl in _csv_list("CONFLUENCE_RESTRICTED_LABELS", "restricted,confidential")
            ],
            confluence_space_default_principals=_json_dict(
                "CONFLUENCE_SPACE_DEFAULT_PRINCIPALS", default_space_map
            ),
            auth_mode=os.getenv("AUTH_MODE", "dev_header").lower(),
            google_oauth_client_id=os.getenv("GOOGLE_OAUTH_CLIENT_ID", ""),
            google_service_account_file=os.getenv("GOOGLE_SERVICE_ACCOUNT_FILE", ""),
            google_admin_impersonate_email=os.getenv("GOOGLE_ADMIN_IMPERSONATE_EMAIL", ""),
            google_workspace_domain=os.getenv("GOOGLE_WORKSPACE_DOMAIN", "company.com"),
            dev_user_groups_file=os.getenv(
                "DEV_USER_GROUPS_FILE", "agentic/dev_user_groups.example.json"
            ),
        )
