#!/usr/bin/env python3
"""
Shared Google OAuth helper with separate token files per service.
Google OAuth policy forbids requesting `drive.file` and `youtube.upload`
in the same consent prompt, so each service stores its own token cleanly
under `.auth/` while sharing the same `.auth/google-client-secret.json`.
"""
from __future__ import annotations

from common import PROJECT_ROOT

SERVICE_SCOPES = {
    "drive": ["https://www.googleapis.com/auth/drive.file"],
    "youtube": [
        "https://www.googleapis.com/auth/youtube.upload",
        "https://www.googleapis.com/auth/youtube.readonly",
    ],
    "youtube_manage": [
        "https://www.googleapis.com/auth/youtube.force-ssl",
    ],
}


def get_google_creds(
    env: dict[str, str],
    service_name: str = "drive",
    force_reauth: bool = False,
    login_hint: str = "",
    open_browser: bool = True,
):
    from google.auth.transport.requests import Request
    from google.oauth2.credentials import Credentials
    from google_auth_oauthlib.flow import InstalledAppFlow

    if service_name not in SERVICE_SCOPES:
        raise ValueError(f"Unsupported Google service: {service_name}")

    scopes = SERVICE_SCOPES[service_name]
    secret_path = PROJECT_ROOT / env.get("GOOGLE_CLIENT_SECRET_PATH", ".auth/google-client-secret.json")
    token_path = PROJECT_ROOT / ".auth" / f"google-{service_name}-token.json"

    if not secret_path.exists():
        raise SystemExit(
            f"❌ 找不到 Google OAuth 憑證檔：{secret_path}\n"
            "請從 Google Cloud Console 下載 OAuth Desktop Client JSON 並放到該路徑（已加入 .gitignore）。"
        )

    if force_reauth and token_path.exists():
        token_path.unlink()

    creds = None
    if token_path.exists():
        creds = Credentials.from_authorized_user_file(str(token_path), scopes)
        if not creds.has_scopes(scopes):
            creds = None
    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
        else:
            flow = InstalledAppFlow.from_client_secrets_file(str(secret_path), scopes)
            kwargs = {"port": 0, "prompt": "select_account consent", "open_browser": open_browser}
            if login_hint:
                kwargs["login_hint"] = login_hint
            creds = flow.run_local_server(**kwargs)
        token_path.parent.mkdir(parents=True, exist_ok=True)
        token_path.write_text(creds.to_json(), encoding="utf-8")
    return creds
