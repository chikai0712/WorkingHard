"""Google Workspace By-User Principal Resolver (Situation A: Google SSO + Google Groups).

Produces an immutable UserPrincipal whose `allowed_principals` and `allowed_sensitivities`
are injected directly into SQL WHERE pre-filters before any LLM sees retrieved content.
"""

from __future__ import annotations

import json
import time
from dataclasses import dataclass

from .config import Settings


def normalize_principal(kind: str, value: str) -> str:
    cleaned = value.strip().lower()
    prefix = f"{kind}:"
    return cleaned if cleaned.startswith(prefix) else f"{prefix}{cleaned}"


@dataclass(frozen=True)
class UserPrincipal:
    email: str
    groups: tuple[str, ...]
    allowed_principals: tuple[str, ...]
    allowed_sensitivities: tuple[str, ...]
    auth_source: str  # dev_header | google_oidc

    def can_access(self, chunk_principals: list[str] | tuple[str, ...], chunk_sensitivity: str) -> bool:
        if chunk_sensitivity.lower() not in {s.lower() for s in self.allowed_sensitivities}:
            return False
        user_set = {p.lower() for p in self.allowed_principals}
        chunk_set = {p.lower() for p in chunk_principals}
        return bool(user_set & chunk_set)


class PrincipalResolver:
    """Resolves Google user identity & Google Groups with in-memory TTL caching."""

    def __init__(self, settings: Settings) -> None:
        self.settings = settings
        self._cache: dict[str, tuple[float, UserPrincipal]] = {}
        self._dev_mapping: dict[str, dict] = self._load_dev_mapping()

    def _load_dev_mapping(self) -> dict[str, dict]:
        path = self.settings.dev_user_groups_path
        if not path.exists():
            return {}
        raw = json.loads(path.read_text(encoding="utf-8"))
        return {k.lower(): v for k, v in raw.items() if not k.startswith("_") and isinstance(v, dict)}

    def _build_principal(
        self,
        email: str,
        groups: list[str],
        allowed_sensitivities: list[str],
        auth_source: str,
    ) -> UserPrincipal:
        normalized_email = email.strip().lower()
        normalized_groups = sorted({g.strip().lower() for g in groups if g.strip()})
        principals = ["public", normalize_principal("user", normalized_email)]
        for grp in normalized_groups:
            principals.append(normalize_principal("group", grp))
        # Deduplicate while keeping stable ordering
        unique_principals = tuple(dict.fromkeys(principals))
        unique_sensitivities = tuple(
            dict.fromkeys(s.strip().lower() for s in allowed_sensitivities if s.strip())
        ) or ("public",)
        return UserPrincipal(
            email=normalized_email,
            groups=tuple(normalized_groups),
            allowed_principals=unique_principals,
            allowed_sensitivities=unique_sensitivities,
            auth_source=auth_source,
        )

    def resolve_from_dev_email(self, email: str) -> UserPrincipal:
        """PoC mode: resolve a user from X-User-Email header using dev_user_groups.example.json."""
        key = f"dev:{email.strip().lower()}"
        now = time.time()
        cached = self._cache.get(key)
        if cached and cached[0] > now:
            return cached[1]

        entry = self._dev_mapping.get(email.strip().lower(), {})
        groups = entry.get("groups", [])
        sensitivities = entry.get("allowed_sensitivities", ["public", "internal"] if groups else ["public"])
        principal = self._build_principal(
            email=email,
            groups=groups,
            allowed_sensitivities=sensitivities,
            auth_source="dev_header",
        )
        self._cache[key] = (now + self.settings.principal_cache_ttl_seconds, principal)
        return principal

    def _fetch_google_groups_via_directory_api(self, email: str) -> list[str]:
        """Fetch live Google Workspace groups using a Service Account with Domain-Wide Delegation.

        Requires read-only scope: https://www.googleapis.com/auth/admin.directory.group.readonly
        """
        sa_file = self.settings.google_service_account_file
        impersonate = self.settings.google_admin_impersonate_email
        if not sa_file or not impersonate:
            # Fallback to local mapping when Workspace Admin DWD is not configured yet
            entry = self._dev_mapping.get(email.strip().lower(), {})
            return list(entry.get("groups", []))

        from google.oauth2 import service_account  # type: ignore
        from googleapiclient.discovery import build  # type: ignore

        scopes = ["https://www.googleapis.com/auth/admin.directory.group.readonly"]
        creds = service_account.Credentials.from_service_account_file(
            sa_file, scopes=scopes
        ).with_subject(impersonate)
        service = build("admin", "directory_v1", credentials=creds, cache_discovery=False)

        groups: list[str] = []
        page_token: str | None = None
        while True:
            resp = (
                service.groups()
                .list(userKey=email, pageToken=page_token)
                .execute()
            )
            for grp in resp.get("groups", []):
                grp_email = grp.get("email")
                if grp_email:
                    groups.append(grp_email.lower())
            page_token = resp.get("nextPageToken")
            if not page_token:
                break
        return groups

    def resolve_from_google_id_token(self, id_token_str: str) -> UserPrincipal:
        """Production Situation A mode: verify Google OIDC ID Token and resolve Google Groups."""
        if not self.settings.google_oauth_client_id:
            raise ValueError("GOOGLE_OAUTH_CLIENT_ID must be set when AUTH_MODE=google_oidc")

        from google.auth.transport import requests as google_requests  # type: ignore
        from google.oauth2 import id_token  # type: ignore

        claims = id_token.verify_oauth2_token(
            id_token_str,
            google_requests.Request(),
            self.settings.google_oauth_client_id,
        )
        if not claims.get("email_verified"):
            raise PermissionError("Google account email is not verified")

        email = str(claims["email"]).lower()
        hosted_domain = str(claims.get("hd", "")).lower()
        expected_domain = self.settings.google_workspace_domain.lower()
        if expected_domain and hosted_domain and hosted_domain != expected_domain:
            raise PermissionError(f"Google Workspace domain mismatch: {hosted_domain}")

        cache_key = f"google:{email}"
        now = time.time()
        cached = self._cache.get(cache_key)
        if cached and cached[0] > now:
            return cached[1]

        groups = self._fetch_google_groups_via_directory_api(email)
        # Allow restricted only when user belongs to at least one workspace group;
        # chunk-level `allowed_principals` still enforces exact page/space membership.
        sensitivities = ["public", "internal", "restricted"] if groups else ["public", "internal"]
        principal = self._build_principal(
            email=email,
            groups=groups,
            allowed_sensitivities=sensitivities,
            auth_source="google_oidc",
        )
        self._cache[cache_key] = (now + self.settings.principal_cache_ttl_seconds, principal)
        return principal

    def resolve_request(
        self,
        *,
        authorization_header: str | None = None,
        dev_user_email: str | None = None,
    ) -> UserPrincipal:
        if self.settings.auth_mode == "google_oidc":
            if not authorization_header or not authorization_header.lower().startswith("bearer "):
                raise PermissionError("Missing Bearer Google ID Token")
            token = authorization_header.split(" ", 1)[1].strip()
            return self.resolve_from_google_id_token(token)

        if not dev_user_email:
            raise PermissionError("Missing X-User-Email header in dev_header auth mode")
        return self.resolve_from_dev_email(dev_user_email)
