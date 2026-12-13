#!/usr/bin/env python3
"""
Stage 9C: Publish to Facebook Page via Meta's official Graph API (Anti-Throttling Funnel).

Strategy (2025-2026 Meta Algorithm Best Practice):
  - Main post NEVER puts the YouTube URL in the caption body (prevents 70-90% reach throttling).
  - Mode `reel` (auto default when `*-shorts.mp4` exists): Uploads 9:16 vertical bilingual Shorts
    via Meta's 3-step `/video_reels` API.
  - Mode `photo` (fallback or explicit): Uploads the blockbuster billboard-ad cover PNG via `/photos`.
  - Waits `--comment-delay` seconds (default 45s) and automatically drops the YouTube link in the
    FIRST COMMENT (`POST /{post_id}/comments`)!

Usage:
  node scripts/run.mjs py scripts/publish/post-facebook.py --whoami
  node scripts/run.mjs py scripts/publish/post-facebook.py episodes/ep02-meta-muse-10min/episode.json --youtube-url https://youtu.be/fIqwgBrZFFI
  node scripts/run.mjs py scripts/publish/post-facebook.py episodes/ep02-meta-muse-10min/episode.json --youtube-url https://youtu.be/fIqwgBrZFFI --mode photo
"""
from __future__ import annotations

import argparse
import getpass
import json
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

from common import (
    PROJECT_ROOT,
    build_publish_payload,
    emit_result,
    load_env_local,
    meta_graph_api_base,
    refuse_inside_agent_run,
    require_env,
    set_env_local_value,
)


def load_fresh_env_local() -> dict[str, str]:
    """Read .env.local fresh from disk so rotated tokens take effect immediately
    even when spawned by a long-running Telegram bot whose os.environ has older values."""
    env = load_env_local()
    env_file = PROJECT_ROOT / ".env.local"
    if env_file.exists():
        for raw in env_file.read_text(encoding="utf-8").splitlines():
            line = raw.strip()
            if not line or line.startswith("#") or "=" not in line:
                continue
            k, v = line.split("=", 1)
            env[k.strip()] = v.strip().strip('"').strip("'")
    return env

# Version comes from .env.local META_GRAPH_API_VERSION (default in common.py); v21.0 is removed on 2027-01-21.
FB_API = meta_graph_api_base(load_env_local())


def fb_get(url: str) -> dict:
    try:
        with urllib.request.urlopen(url, timeout=35) as resp:
            return json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as err:
        body = err.read().decode("utf-8", errors="replace")
        raise RuntimeError(f"Facebook Graph GET HTTP {err.code}: {body}") from err


def fb_post_form(url: str, params: dict[str, str]) -> dict:
    data = urllib.parse.urlencode(params).encode("utf-8")
    req = urllib.request.Request(url, data=data, method="POST")
    try:
        with urllib.request.urlopen(req, timeout=60) as resp:
            return json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as err:
        body = err.read().decode("utf-8", errors="replace")
        raise RuntimeError(f"Facebook Graph POST HTTP {err.code}: {body}") from err


def fb_post_photo(page_id: str, token: str, image_path: Path, caption: str, published: bool = True) -> dict:
    boundary = f"----AIVideoStudioFB{int(time.time() * 1000)}"
    parts: list[bytes] = []

    def add_field(k: str, v: str) -> None:
        parts.append(
            f'--{boundary}\r\nContent-Disposition: form-data; name="{k}"\r\n\r\n{v}\r\n'.encode("utf-8")
        )

    add_field("access_token", token)
    if caption:
        add_field("caption", caption)
    add_field("published", "true" if published else "false")
    if not published:
        add_field("temporary", "false")

    mime = "image/png" if image_path.suffix.lower() == ".png" else "image/jpeg"
    parts.append(
        (
            f'--{boundary}\r\nContent-Disposition: form-data; name="source"; filename="{image_path.name}"\r\n'
            f"Content-Type: {mime}\r\n\r\n"
        ).encode("utf-8")
        + image_path.read_bytes()
        + b"\r\n"
    )
    parts.append(f"--{boundary}--\r\n".encode("utf-8"))
    body = b"".join(parts)

    req = urllib.request.Request(
        f"{FB_API}/{page_id}/photos",
        data=body,
        headers={"Content-Type": f"multipart/form-data; boundary={boundary}"},
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=60) as resp:
            return json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as err:
        err_body = err.read().decode("utf-8", errors="replace")
        raise RuntimeError(f"Facebook Photo Upload HTTP {err.code}: {err_body}") from err


def fb_post_reel(page_id: str, token: str, video_path: Path, description: str) -> dict:
    # Step 1: Initialize resumable Reel upload session
    init_res = fb_post_form(
        f"{FB_API}/{page_id}/video_reels",
        {
            "upload_phase": "start",
            "access_token": token,
        },
    )
    video_id = str(init_res["video_id"])
    upload_url = init_res["upload_url"]

    # Step 2: Upload MP4 binary to rupload.facebook.com
    mp4_bytes = video_path.read_bytes()
    up_req = urllib.request.Request(
        upload_url,
        data=mp4_bytes,
        headers={
            "Authorization": f"OAuth {token}",
            "offset": "0",
            "file_size": str(len(mp4_bytes)),
            "Content-Type": "application/octet-stream",
        },
        method="POST",
    )
    try:
        with urllib.request.urlopen(up_req, timeout=180) as resp:
            json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as err:
        err_body = err.read().decode("utf-8", errors="replace")
        raise RuntimeError(f"Facebook Reel Binary Upload HTTP {err.code}: {err_body}") from err

    # Step 3: Finalize & publish Reel
    fin_res = fb_post_form(
        f"{FB_API}/{page_id}/video_reels",
        {
            "upload_phase": "finish",
            "video_id": video_id,
            "video_state": "PUBLISHED",
            "description": description,
            "access_token": token,
        },
    )
    fin_res["video_id"] = video_id
    return fin_res


def build_comment_candidates(page_id: str, post_id: str = "", video_id: str = "") -> list[str]:
    """Build valid Meta Graph API v25+ comment target IDs.

    Meta rejects bare numeric Reel `post_id`s (without `{page_id}_`) with
    `(#12) singular statuses API is deprecated for versions v2.4 and higher`.
    For Reels/Videos, `/{video_id}/comments` and `/{page_id}_{post_id}/comments` are valid.
    """
    candidates: list[str] = []
    if video_id:
        candidates.append(str(video_id))
    if post_id:
        pid = str(post_id)
        if "_" in pid:
            candidates.append(pid)
        elif page_id:
            candidates.append(f"{page_id}_{pid}")
        else:
            candidates.append(pid)
    # Deduplicate while preserving order
    seen: set[str] = set()
    return [c for c in candidates if not (c in seen or seen.add(c))]


def post_first_comment(
    object_ids: str | list[str], token: str, youtube_url: str, title: str
) -> dict:
    comment_msg = (
        f"📺 完整高畫質 YouTube 教學看這裡（附中英雙語字幕＋章節時間軸）：\n"
        f"{youtube_url}\n\n"
        f"👍 喜歡記得訂閱「AI 條條通」並開啟小鈴鐺！"
    )
    targets = [object_ids] if isinstance(object_ids, str) else list(object_ids)
    last_err: Exception | None = None
    for idx, oid in enumerate(targets):
        try:
            res = fb_post_form(
                f"{FB_API}/{oid}/comments",
                {
                    "message": comment_msg,
                    "access_token": token,
                },
            )
            res["comment_target_id"] = oid
            return res
        except Exception as exc:
            last_err = exc
            if idx < len(targets) - 1:
                time.sleep(2)
    raise RuntimeError(str(last_err)) from last_err


def resolve_page_credentials(env: dict[str, str]) -> tuple[str, str, str]:
    """Resolve (page_id, page_access_token, page_name) seamlessly for BOTH Page Tokens & User Tokens."""
    token = require_env(env, "FACEBOOK_PAGE_ACCESS_TOKEN")
    page_id = env.get("FACEBOOK_PAGE_ID", "").strip()

    # Try /me/accounts first (succeeds when token is a User Access Token)
    try:
        accts = fb_get(f"{FB_API}/me/accounts?fields=id,name,access_token&access_token={urllib.parse.quote(token)}")
        pages = accts.get("data", [])
        if pages:
            if page_id:
                chosen = next((p for p in pages if str(p.get("id")) == page_id), pages[0])
            else:
                chosen = next((p for p in pages if "AI" in p.get("name", "") or "條條通" in p.get("name", "")), pages[0])
            return str(chosen["id"]), str(chosen["access_token"]), str(chosen.get("name", ""))
        if not page_id:
            raise SystemExit(
                "❌ 這個帳號底下目前找不到任何 Facebook 粉絲專頁！請先確認你已建立粉絲專頁，並在授權彈窗中勾選它。"
            )
    except RuntimeError:
        # Token is already a Page Access Token (Page objects do not support /me/accounts)
        pass

    target = page_id or "me"
    info = fb_get(f"{FB_API}/{target}?fields=id,name&access_token={urllib.parse.quote(token)}")
    return str(info["id"]), token, str(info.get("name", ""))


def exchange_permanent_page_token(env: dict[str, str], user_token: str = "", app_id: str = "", app_secret: str = "") -> dict:
    """Convert a User Access Token into a Never-Expiring Facebook Page Access Token and save to .env.local.

    Two supported paths:
      1) No App Secret needed: User already clicked 'Extend Access Token' in Meta Access Token Debugger
         to get a 60-day Long-Lived User Token -> `/me/accounts` returns a NEVER-EXPIRING Page Token.
      2) With App ID + App Secret: Exchanges a 1-hour Graph API Explorer User Token -> 60-day Long-Lived
         User Token via `fb_exchange_token` -> `/me/accounts` returns a NEVER-EXPIRING Page Token.
    """
    raw_token = user_token.strip()
    if not raw_token:
        print("🔐 換取「永不過期」Facebook 粉絲專頁權杖（不會在畫面上印出任何權杖明文）")
        print("   ▶ 方法 A（免 App Secret）：在 Graph API Explorer 產生「用戶權杖」➜ 點藍色 i ➜ 在存取權杖工具開啟 ➜ 最下方按「延長存取權杖」➜ 貼上那串 60 天用戶權杖")
        print("   ▶ 方法 B（有 App ID＋Secret）：直接貼上 Graph API Explorer 的短效用戶權杖，並於下方輸入 App ID 與 App Secret\n")
        raw_token = getpass.getpass("請貼上 Facebook 用戶權杖（輸入時不會顯示字元，貼完按 Enter）：").strip()
    raw_token = "".join(raw_token.split()).strip('"').strip("'")
    if not raw_token:
        raise SystemExit("❌ 未輸入權杖，已取消。")

    aid = (app_id or env.get("FACEBOOK_APP_ID", "")).strip()
    asec = (app_secret or env.get("FACEBOOK_APP_SECRET", "")).strip()
    if not aid and not asec and not user_token:
        ans = input("你剛才貼的是「已延長過的 60 天長效用戶權杖」嗎？(Y/n，選 n 可填入 App ID/Secret 自動延長)：").strip().lower()
        if ans == "n":
            aid = input("請輸入 Meta 應用程式編號（App ID）：").strip()
            asec = getpass.getpass("請輸入 Meta 應用程式密鑰（App Secret，不會顯示）：").strip()

    working_user_token = raw_token
    if aid and asec:
        print("🔄 正在透過 Meta OAuth 將短效用戶權杖升級為 60 天長效用戶權杖...")
        qs = urllib.parse.urlencode(
            {
                "grant_type": "fb_exchange_token",
                "client_id": aid,
                "client_secret": asec,
                "fb_exchange_token": raw_token,
            }
        )
        ex = fb_get(f"{FB_API}/oauth/access_token?{qs}")
        working_user_token = str(ex["access_token"])
        set_env_local_value("FACEBOOK_APP_ID", aid)
        set_env_local_value("FACEBOOK_APP_SECRET", asec)

    print("🔍 正在辨識權杖類型並換取「永不過期」粉絲專頁權杖...")
    # Step 1: Always validate token with `/me?fields=id,name` (valid for BOTH User & Page tokens)
    # Never swallow the error — show the real Meta API message if token is invalid/expired/truncated.
    try:
        me_basic = fb_get(
            f"{FB_API}/me?fields=id,name&access_token={urllib.parse.quote(working_user_token)}"
        )
    except RuntimeError as err:
        raise SystemExit(
            f"❌ Meta 驗證你貼上的權杖失敗（權杖可能複製不完整、多貼到空白，或已過期）：\n{err}"
        ) from err

    me_id = str(me_basic.get("id", ""))
    me_name = str(me_basic.get("name", ""))
    preferred_id = env.get("FACEBOOK_PAGE_ID", "").strip()

    # Step 2: Check whether this token is ALREADY a Page Access Token
    is_page_token = False
    page_category = ""
    try:
        page_probe = fb_get(
            f"{FB_API}/me?fields=id,name,category&access_token={urllib.parse.quote(working_user_token)}"
        )
        if page_probe.get("category"):
            is_page_token = True
            page_category = str(page_probe["category"])
    except RuntimeError:
        # User nodes reject `category` field -> means this is a User Access Token
        is_page_token = False

    if is_page_token or (preferred_id and me_id == preferred_id):
        page_id = me_id
        page_name = me_name
        page_token = working_user_token
        extra = f"（類別：{page_category}）" if page_category else ""
        print(f"✅ 偵測到你貼上的是粉絲專頁權杖：{page_name}（ID: {page_id}）{extra}")
    else:
        # Step 3: User Access Token -> fetch managed Pages via `/me/accounts`
        try:
            accts = fb_get(
                f"{FB_API}/me/accounts?fields=id,name,access_token&access_token={urllib.parse.quote(working_user_token)}"
            )
            pages = accts.get("data", [])
        except RuntimeError as err:
            raise SystemExit(f"❌ 呼叫 /me/accounts 失敗：\n{err}") from err

        if not pages:
            raise SystemExit(
                f"❌ 目前貼上的是「個人用戶權杖（{me_name} / ID: {me_id}）」，但 `/me/accounts` 回傳空清單（找不到任何已授權的粉絲專頁）！\n"
                "👉 最快解法：\n"
                "   1) 在 Graph API Explorer 右側「用戶或粉絲專頁」選你的粉專（例如 AI 條條通）\n"
                "   2) 點藍色 i ➜ 按「以存取權杖工具開啟」➜ 滑到最下方按「延長存取權杖」\n"
                "   3) 複製**最下方新出現的那串延長後權杖**，再跑一次 npm run auth:facebook"
            )

        chosen = next((p for p in pages if str(p.get("id")) == preferred_id), None) if preferred_id else None
        if not chosen:
            chosen = next((p for p in pages if "AI" in p.get("name", "") or "條條通" in p.get("name", "")), pages[0])
        page_id = str(chosen["id"])
        page_name = str(chosen.get("name", ""))
        page_token = str(chosen["access_token"])

    # Verify the new Page Token works right away
    info = fb_get(f"{FB_API}/{page_id}?fields=id,name,link,fan_count&access_token={urllib.parse.quote(page_token)}")

    # Optional expiration check via debug_token when App ID & Secret are available
    expires_note = "（若剛才用的是 60 天長效用戶權杖，此粉專權杖即為永不過期）"
    if aid and asec:
        try:
            app_tok = f"{aid}|{asec}"
            dbg = fb_get(
                f"{FB_API}/debug_token?input_token={urllib.parse.quote(page_token)}&access_token={urllib.parse.quote(app_tok)}"
            )
            exp = int((dbg.get("data") or {}).get("expires_at", -1))
            if exp == 0:
                expires_note = "✅ Meta 官方驗證：expires_at = 0（永久有效，永不過期！）"
            elif exp > 0:
                expires_note = f"⚠️ 到期時間戳：{exp}（建議改用長效用戶權杖重換）"
        except Exception:
            pass

    set_env_local_value("FACEBOOK_PAGE_ID", page_id)
    set_env_local_value("FACEBOOK_PAGE_ACCESS_TOKEN", page_token)
    print(f"✅ 已將新粉專權杖安全寫入 .env.local！")
    print(f"   📌 粉絲專頁：{page_name}（ID: {page_id}）")
    print(f"   ⏳ 效期狀態：{expires_note}")
    print("   👉 現在直接回 Telegram 點「🔁 重試失敗平台」，就會立刻補發到 Facebook 粉專囉！")
    return {"page_id": page_id, "page_name": page_name, "facebook_page": info, "expires_note": expires_note}


def fb_update_branding(page_id: str, token: str, avatar_path: Path, cover_path: Path) -> dict:
    """Update Facebook Page profile picture & cover photo via Graph API."""
    out: dict = {"page_id": page_id}

    # 1) Profile picture (POST /{page_id}/picture with uploaded photo ID or multipart source)
    if avatar_path.exists():
        try:
            # Upload avatar as unpublished photo first, then assign via `photo` param (or fallback to multipart `/picture`)
            av_photo = fb_post_photo(page_id, token, avatar_path, caption="", published=False)
            av_id = str(av_photo.get("id", ""))
            pic_res = fb_post_form(
                f"{FB_API}/{page_id}/picture",
                {"photo": av_id, "access_token": token},
            )
            out["avatar"] = {"ok": True, "photo_id": av_id, "response": pic_res}
        except Exception as err1:
            # Fallback: direct multipart upload to /{page_id}/picture
            try:
                boundary = f"----AIVideoStudioFBAvatar{int(time.time() * 1000)}"
                parts = [
                    f'--{boundary}\r\nContent-Disposition: form-data; name="access_token"\r\n\r\n{token}\r\n'.encode("utf-8"),
                    (
                        f'--{boundary}\r\nContent-Disposition: form-data; name="source"; filename="{avatar_path.name}"\r\n'
                        f"Content-Type: image/png\r\n\r\n"
                    ).encode("utf-8")
                    + avatar_path.read_bytes()
                    + b"\r\n",
                    f"--{boundary}--\r\n".encode("utf-8"),
                ]
                req = urllib.request.Request(
                    f"{FB_API}/{page_id}/picture",
                    data=b"".join(parts),
                    headers={"Content-Type": f"multipart/form-data; boundary={boundary}"},
                    method="POST",
                )
                with urllib.request.urlopen(req, timeout=60) as resp:
                    out["avatar"] = {"ok": True, "response": json.loads(resp.read().decode("utf-8"))}
            except Exception as err2:
                out["avatar"] = {"ok": False, "error": f"{err1} | fallback: {err2}"}

    # 2) Cover photo (upload unpublished photo -> POST /{page_id} with cover={photo_id})
    if cover_path.exists():
        try:
            cov_photo = fb_post_photo(page_id, token, cover_path, caption="", published=False)
            cov_id = str(cov_photo.get("id", ""))
            cov_res = fb_post_form(
                f"{FB_API}/{page_id}",
                {
                    "cover": cov_id,
                    "offset_y": "0",
                    "no_feed_story": "true",
                    "access_token": token,
                },
            )
            out["cover"] = {"ok": True, "photo_id": cov_id, "response": cov_res}
        except Exception as err:
            out["cover"] = {"ok": False, "error": str(err)}

    return out


def main() -> None:
    parser = argparse.ArgumentParser(description="Publish Reel or Ad-Poster Photo + Delayed 1st-Comment YouTube Link to Facebook Page")
    parser.add_argument("episode_json", nargs="?", type=Path)
    parser.add_argument("--youtube-url", default="")
    parser.add_argument("--mode", choices=["auto", "reel", "photo"], default="")
    parser.add_argument("--comment-delay", type=int, default=-1, help="Seconds to wait before posting 1st comment link (default 45)")
    parser.add_argument("--whoami", action="store_true", help="Verify Facebook Page ID & Access Token")
    parser.add_argument("--make-permanent", action="store_true", help="Exchange a User Token into a Never-Expiring Page Access Token and save to .env.local")
    parser.add_argument("--comment-only", default="", help="Only post the 1st-comment YouTube link onto an existing Reel video_id or {page_id}_{post_id}")
    parser.add_argument("--update-branding", action="store_true", help="Upload public/branding/ avatar & cover photo to Facebook Page")
    args = parser.parse_args()
    if not args.whoami and not args.make_permanent:
        refuse_inside_agent_run("發文到 Facebook")

    env = load_fresh_env_local()
    if args.make_permanent:
        exchange_permanent_page_token(env)
        return

    page_id, token, page_name = resolve_page_credentials(env)

    if args.whoami:
        info = fb_get(f"{FB_API}/{page_id}?fields=id,name,link,fan_count&access_token={urllib.parse.quote(token)}")
        print(json.dumps({"facebook_page": info, "auto_detected_name": page_name}, ensure_ascii=False, indent=2))
        return

    if args.update_branding:
        avatar = PROJECT_ROOT / "public" / "branding" / "youtube-avatar-800x800.png"
        cover = PROJECT_ROOT / "public" / "branding" / "facebook-cover-1640x624.png"
        if not cover.exists():
            cover = PROJECT_ROOT / "public" / "branding" / "youtube-banner-2560x1440.png"
        res = fb_update_branding(page_id, token, avatar, cover)
        emit_result(res)
        return

    if args.comment_only:
        if not args.youtube_url:
            raise SystemExit("Usage: post-facebook.py --comment-only <video_id_or_page_post_id> --youtube-url <url>")
        targets = build_comment_candidates(
            page_id,
            post_id=args.comment_only if "_" in args.comment_only else "",
            video_id="" if "_" in args.comment_only else args.comment_only,
        )
        if "_" not in args.comment_only:
            targets.append(f"{page_id}_{args.comment_only}")
        c_res = post_first_comment(targets, token, args.youtube_url, "")
        emit_result({"page_id": page_id, "first_comment_id": c_res.get("id", ""), "response": c_res})
        return

    if not args.episode_json or not args.youtube_url:
        raise SystemExit("Usage: post-facebook.py <episode.json> --youtube-url <url> [--mode auto|reel|photo] | --whoami")

    payload = build_publish_payload(args.episode_json.resolve())
    mode = args.mode or env.get("FACEBOOK_POST_MODE", "auto").strip().lower() or "auto"
    delay_sec = args.comment_delay if args.comment_delay >= 0 else int(env.get("FACEBOOK_COMMENT_DELAY_SEC", "45"))

    shorts_path = Path(payload["shorts_path"]) if payload.get("shorts_path") else None
    thumb_path = Path(payload["thumbnail_path"]) if payload.get("thumbnail_path") else None

    if mode == "auto":
        mode = "reel" if (shorts_path and shorts_path.exists()) else "photo"

    caption = payload["facebook_caption"]
    result: dict = {"mode": mode, "page_id": page_id}

    comment_targets: list[str] = []
    if mode == "reel":
        if not shorts_path or not shorts_path.exists():
            raise SystemExit(f"❌ 找不到 9:16 短片檔：{shorts_path}，可改用 --mode photo 發布大封面圖文。")
        reel_res = fb_post_reel(page_id, token, shorts_path, caption)
        post_id = str(reel_res.get("post_id") or "")
        video_id = str(reel_res.get("video_id") or "")
        target_id = post_id or video_id
        comment_targets = build_comment_candidates(page_id, post_id=post_id, video_id=video_id)
        result["facebook_post_id"] = target_id
        result["reel_response"] = reel_res
    else:
        if not thumb_path or not thumb_path.exists():
            raise SystemExit(f"❌ 找不到封面圖檔：{thumb_path}")
        photo_res = fb_post_photo(page_id, token, thumb_path, caption)
        post_id = str(photo_res.get("post_id") or photo_res.get("id") or "")
        target_id = post_id
        comment_targets = build_comment_candidates(page_id, post_id=post_id)
        result["facebook_post_id"] = target_id
        result["photo_response"] = photo_res

    if comment_targets:
        if delay_sec > 0:
            time.sleep(delay_sec)
        try:
            c_res = post_first_comment(comment_targets, token, args.youtube_url, payload["title"])
            result["first_comment_id"] = c_res.get("id", "")
            result["comment_target_id"] = c_res.get("comment_target_id", "")
        except Exception as exc:
            result["first_comment_warning"] = f"主文已發成功，但自動留言失敗（可手動補置頂留言）：{exc}"

    emit_result(result)


if __name__ == "__main__":
    main()
