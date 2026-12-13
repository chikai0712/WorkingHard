#!/usr/bin/env python3
"""
Stage 9D: Publish to your LinkedIn personal profile via the official LinkedIn API
("Share on LinkedIn" product, scope w_member_social).

Strategy:
  - Mode `video` (default when `*-shorts.mp4` exists): native 9:16 video post via the Videos API
    (initializeUpload -> upload parts -> finalizeUpload -> wait AVAILABLE -> Posts API),
    caption without external link, then a first comment with the YouTube link.
  - Mode `article` (fallback / explicit): link post with the YouTube URL.

One-time setup (see scripts/publish/LINKEDIN_SETUP.md):
  1. LinkedIn Developer Portal -> create app -> Products: "Share on LinkedIn" +
     "Sign In with LinkedIn using OpenID Connect"
  2. Auth tab: add redirect URL  http://localhost:8765/callback
  3. .env.local: LINKEDIN_CLIENT_ID=... / LINKEDIN_CLIENT_SECRET=...
  4. npm run auth:linkedin   (opens browser; token is valid 60 days, re-run to renew)

Usage:
  node scripts/run.mjs py scripts/publish/post-linkedin.py --auth
  node scripts/run.mjs py scripts/publish/post-linkedin.py --whoami
  node scripts/run.mjs py scripts/publish/post-linkedin.py episodes/<ep>/episode.json --youtube-url https://youtu.be/xxx [--mode auto|video|article]
"""
from __future__ import annotations

import argparse
import datetime as dt
import http.server
import json
import re
import secrets
import time
import urllib.error
import urllib.parse
import urllib.request
import webbrowser
from pathlib import Path

from common import build_publish_payload, emit_result, load_env_local, refuse_inside_agent_run, require_env, set_env_local_value

API = "https://api.linkedin.com"
DEFAULT_LINKEDIN_VERSION = "202609"
REDIRECT_PORT = 8765
REDIRECT_URI = f"http://localhost:{REDIRECT_PORT}/callback"
SCOPES = "openid profile w_member_social"


# ------------------------------------------------------------------------------
# HTTP helpers
# ------------------------------------------------------------------------------
def li_headers(env: dict[str, str], token: str, extra: dict | None = None) -> dict:
    h = {
        "Authorization": f"Bearer {token}",
        "LinkedIn-Version": (env.get("LINKEDIN_API_VERSION") or DEFAULT_LINKEDIN_VERSION).strip(),
        "X-Restli-Protocol-Version": "2.0.0",
    }
    if extra:
        h.update(extra)
    return h


def http_call(method: str, url: str, headers: dict, body: bytes | None = None, timeout: int = 60):
    req = urllib.request.Request(url, data=body, headers=headers, method=method)
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            raw = resp.read()
            data = json.loads(raw.decode("utf-8")) if raw.strip() else {}
            return resp.status, dict(resp.headers), data
    except urllib.error.HTTPError as err:
        detail = err.read().decode("utf-8", errors="replace")
        hint = ""
        if err.code == 401:
            hint = "（LinkedIn Token 過期或失效，請執行 npm run auth:linkedin 重新登入）"
        elif err.code == 426:
            hint = "（LinkedIn API 版本已下線，請在 .env.local 把 LINKEDIN_API_VERSION 改成較新的 YYYYMM）"
        raise RuntimeError(f"LinkedIn {method} {url.split('?')[0]} HTTP {err.code}{hint}: {detail[:600]}") from err


def li_json(env, token, method, path, payload=None, timeout=60):
    body = json.dumps(payload).encode("utf-8") if payload is not None else None
    extra = {"Content-Type": "application/json"} if body is not None else None
    return http_call(method, f"{API}{path}", li_headers(env, token, extra), body, timeout)


# ------------------------------------------------------------------------------
# LinkedIn "little text" (commentary) escaping
# ------------------------------------------------------------------------------
_RESERVED = re.compile(r"([\\|{}@\[\]()<>#*_~])")


def little_text(text: str) -> str:
    return _RESERVED.sub(r"\\\1", text)


def hashtag(tag: str) -> str:
    tag = re.sub(r"[^\w]", "", tag)
    return "{hashtag|\\#|" + tag + "}" if tag else ""


# ------------------------------------------------------------------------------
# OAuth (3-legged, local redirect)
# ------------------------------------------------------------------------------
def run_auth(env: dict[str, str]) -> dict:
    client_id = require_env(env, "LINKEDIN_CLIENT_ID")
    client_secret = require_env(env, "LINKEDIN_CLIENT_SECRET")
    state = secrets.token_urlsafe(16)
    got: dict = {}

    class Handler(http.server.BaseHTTPRequestHandler):
        def do_GET(self):
            q = urllib.parse.parse_qs(urllib.parse.urlparse(self.path).query)
            if not self.path.startswith("/callback"):
                self.send_response(404)
                self.end_headers()
                return
            got.update({k: v[0] for k, v in q.items()})
            ok = got.get("state") == state and "code" in got
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.end_headers()
            msg = "✅ LinkedIn 授權完成，可以關掉這個分頁了。" if ok else f"❌ 授權失敗：{got.get('error_description', got)}"
            self.wfile.write(f"<h2>{msg}</h2>".encode("utf-8"))

        def log_message(self, *a):
            pass

    server = http.server.HTTPServer(("localhost", REDIRECT_PORT), Handler)
    server.timeout = 300
    auth_url = "https://www.linkedin.com/oauth/v2/authorization?" + urllib.parse.urlencode(
        {"response_type": "code", "client_id": client_id, "redirect_uri": REDIRECT_URI, "state": state, "scope": SCOPES}
    )
    print(f"🌐 請在瀏覽器登入 LinkedIn 並按「允許」：\n{auth_url}\n", flush=True)
    webbrowser.open(auth_url)
    deadline = time.time() + 300
    while "code" not in got and "error" not in got and time.time() < deadline:
        server.handle_request()
    server.server_close()
    if got.get("state") != state or "code" not in got:
        raise SystemExit(f"❌ LinkedIn 授權失敗或逾時：{got.get('error_description') or got or 'timeout'}")

    form = urllib.parse.urlencode(
        {
            "grant_type": "authorization_code",
            "code": got["code"],
            "redirect_uri": REDIRECT_URI,
            "client_id": client_id,
            "client_secret": client_secret,
        }
    ).encode("utf-8")
    _, _, tok = http_call(
        "POST", "https://www.linkedin.com/oauth/v2/accessToken",
        {"Content-Type": "application/x-www-form-urlencoded"}, form,
    )
    access = tok["access_token"]
    expires_at = dt.datetime.now() + dt.timedelta(seconds=int(tok.get("expires_in", 5184000)))
    _, _, me = http_call("GET", f"{API}/v2/userinfo", {"Authorization": f"Bearer {access}"})
    set_env_local_value("LINKEDIN_ACCESS_TOKEN", access)
    set_env_local_value("LINKEDIN_PERSON_URN", f"urn:li:person:{me['sub']}")
    set_env_local_value("LINKEDIN_TOKEN_EXPIRES_AT", expires_at.isoformat(timespec="seconds"))
    return {"authorized": True, "name": me.get("name", ""), "expires_at": expires_at.isoformat(timespec="seconds")}


# ------------------------------------------------------------------------------
# Publishing
# ------------------------------------------------------------------------------
def author_urn(env: dict[str, str]) -> str:
    urn = (env.get("LINKEDIN_AUTHOR_URN") or env.get("LINKEDIN_PERSON_URN") or "").strip()
    if not urn:
        raise SystemExit("❌ 缺少 LINKEDIN_PERSON_URN，請先執行 npm run auth:linkedin")
    return urn


def upload_video(env, token, owner: str, video_path: Path) -> str:
    size = video_path.stat().st_size
    _, _, init = li_json(
        env, token, "POST", "/rest/videos?action=initializeUpload",
        {"initializeUploadRequest": {"owner": owner, "fileSizeBytes": size, "uploadCaptions": False, "uploadThumbnail": False}},
    )
    val = init["value"]
    video_urn = val["video"]
    etags: list[str] = []
    with open(video_path, "rb") as fh:
        for ins in val["uploadInstructions"]:
            first, last = int(ins["firstByte"]), int(ins["lastByte"])
            fh.seek(first)
            chunk = fh.read(last - first + 1)
            _, hdrs, _ = http_call(
                "PUT", ins["uploadUrl"],
                {"Authorization": f"Bearer {token}", "Content-Type": "application/octet-stream"}, chunk, timeout=300,
            )
            etag = hdrs.get("ETag") or hdrs.get("etag") or ""
            etags.append(etag.strip('"') if etag else etag)
    li_json(
        env, token, "POST", "/rest/videos?action=finalizeUpload",
        {"finalizeUploadRequest": {"video": video_urn, "uploadToken": val.get("uploadToken", ""), "uploadedPartIds": etags}},
    )
    # Wait until LinkedIn finishes processing
    deadline = time.time() + 600
    enc = urllib.parse.quote(video_urn, safe="")
    while time.time() < deadline:
        _, _, st = li_json(env, token, "GET", f"/rest/videos/{enc}")
        status = st.get("status", "")
        if status == "AVAILABLE":
            return video_urn
        if status in ("PROCESSING_FAILED",):
            raise RuntimeError(f"LinkedIn 影片處理失敗：{st}")
        time.sleep(6)
    raise RuntimeError("LinkedIn 影片處理逾時（>10 分鐘）")


def create_post(env, token, author: str, commentary: str, content: dict | None) -> str:
    payload = {
        "author": author,
        "commentary": commentary,
        "visibility": "PUBLIC",
        "distribution": {"feedDistribution": "MAIN_FEED", "targetEntities": [], "thirdPartyDistributionChannels": []},
        "lifecycleState": "PUBLISHED",
        "isReshareDisabledByAuthor": False,
    }
    if content:
        payload["content"] = content
    _, hdrs, _ = li_json(env, token, "POST", "/rest/posts", payload)
    return hdrs.get("x-restli-id") or hdrs.get("X-RestLi-Id") or hdrs.get("x-linkedin-id", "")


def post_comment(env, token, author: str, post_urn: str, text: str) -> str:
    enc = urllib.parse.quote(post_urn, safe="")
    _, hdrs, body = li_json(
        env, token, "POST", f"/rest/socialActions/{enc}/comments",
        {"actor": author, "object": post_urn, "message": {"text": text}},
    )
    return str(body.get("id") or hdrs.get("x-restli-id") or "")


def build_texts(payload: dict, youtube_url: str) -> tuple[str, str, str]:
    title = payload["title"]
    # Skip chapter timestamps ("02:10 ..."), numbered command lists ("1) ..."), hashtags and section emojis
    skip = re.compile(r"^(\d{1,2}:\d{2}|\d+\)|#|⏱️|🛡️|📌)")
    desc_lines = [ln.strip() for ln in payload["description"].splitlines() if ln.strip() and not skip.match(ln.strip())]
    summary = "\n".join(desc_lines[:2])[:600]
    tags = " ".join(filter(None, [hashtag(t) for t in ("AI", "生成式AI", "數位轉型", "資訊安全", "AI工具")]))
    video_caption = (
        little_text(f"🔍 {title}\n\n{summary}\n\n🎬 45 秒重點（中英雙語字幕）；完整 10 分鐘實機教學連結放在第一則留言 👇")
        + "\n\n" + tags
    )
    article_caption = little_text(f"🔍 {title}\n\n{summary}\n\n🎬 完整實機教學（中英雙語字幕）：") + "\n\n" + tags
    comment = f"📺 完整影片（附中英雙語字幕＋章節）：{youtube_url}"
    return video_caption, article_caption, comment


def publish(env: dict[str, str], episode_json: Path, youtube_url: str, mode: str) -> dict:
    token = require_env(env, "LINKEDIN_ACCESS_TOKEN")
    author = author_urn(env)
    payload = build_publish_payload(episode_json.resolve())
    shorts = Path(payload["shorts_path"]) if payload.get("shorts_path") else None
    video_caption, article_caption, comment_text = build_texts(payload, youtube_url)

    if mode in ("auto", "video") and shorts and shorts.exists():
        try:
            video_urn = upload_video(env, token, author, shorts)
            post_urn = create_post(env, token, author, video_caption, {"media": {"title": payload["title"][:200], "id": video_urn}})
            res = {"mode": "video", "linkedin_post_urn": post_urn, "post_url": f"https://www.linkedin.com/feed/update/{post_urn}/"}
            if post_urn and youtube_url:
                time.sleep(5)
                try:
                    res["first_comment_id"] = post_comment(env, token, author, post_urn, comment_text)
                except Exception as exc:
                    res["first_comment_warning"] = f"主文已發布，但自動留言連結失敗（可手動補留言）：{exc}"
            return res
        except Exception as exc:
            if mode == "video":
                raise
            fallback_reason = str(exc)[:300]
    else:
        fallback_reason = ""

    post_urn = create_post(
        env, token, author, article_caption,
        {"article": {"source": youtube_url, "title": payload["title"][:200], "description": payload["title"][:200]}},
    )
    res = {"mode": "article", "linkedin_post_urn": post_urn, "post_url": f"https://www.linkedin.com/feed/update/{post_urn}/"}
    if fallback_reason:
        res["video_fallback_reason"] = f"影片上傳失敗，已改發連結貼文：{fallback_reason}"
    return res


def main() -> None:
    parser = argparse.ArgumentParser(description="Publish episode to LinkedIn personal profile")
    parser.add_argument("episode_json", nargs="?", type=Path)
    parser.add_argument("--youtube-url", default="")
    parser.add_argument("--mode", choices=["auto", "video", "article"], default="auto")
    parser.add_argument("--auth", action="store_true", help="Log in to LinkedIn (token valid 60 days)")
    parser.add_argument("--whoami", action="store_true", help="Verify LinkedIn token & show profile + expiry")
    args = parser.parse_args()

    env = load_env_local()
    if args.auth:
        emit_result(run_auth(env))
        return
    if args.whoami:
        token = require_env(env, "LINKEDIN_ACCESS_TOKEN")
        _, _, me = http_call("GET", f"{API}/v2/userinfo", {"Authorization": f"Bearer {token}"})
        emit_result(
            {
                "linkedin_account": me.get("name", ""),
                "author_urn": author_urn(env),
                "token_expires_at": env.get("LINKEDIN_TOKEN_EXPIRES_AT", "(未記錄)"),
            }
        )
        return
    refuse_inside_agent_run("發文到 LinkedIn")
    if not args.episode_json or not args.youtube_url:
        raise SystemExit("Usage: post-linkedin.py <episode.json> --youtube-url <url> [--mode auto|video|article] | --auth | --whoami")
    emit_result(publish(env, args.episode_json, args.youtube_url, args.mode))


if __name__ == "__main__":
    main()
