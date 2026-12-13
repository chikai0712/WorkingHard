#!/usr/bin/env python3
"""
Stage 9B: Publish a 9:16 bilingual Short VIDEO (or TEXT fallback) to Threads via Meta's official
Threads Graph API, with anti-throttling self-reply containing the YouTube full-video URL!

How Threads VIDEO works with zero paid CDN cost:
  1. Temporarily uploads `out/<ep>-shorts.mp4` (< 15 MB) to Google Drive with temporary public read
     permission -> direct HTTPS download URL (`https://drive.google.com/uc?export=download&id=...`).
  2. Creates a Threads VIDEO container (`media_type=VIDEO`, caption WITHOUT external link for max reach).
  3. Polls container `status` until `FINISHED`, publishes via `/threads_publish`.
  4. Immediately deletes the temporary Google Drive file (zero wasted cloud storage!).
  5. Automatically posts a self-reply (`reply_to_id=<post_id>`) directly under the video with the
     full YouTube tutorial link!
  6. If video staging fails for any reason, automatically falls back cleanly to `media_type=TEXT`.

Usage:
  node scripts/run.mjs py scripts/publish/post-threads.py --whoami
  node scripts/run.mjs py scripts/publish/post-threads.py episodes/ep02-meta-muse-10min/episode.json --youtube-url https://youtu.be/fIqwgBrZFFI
  node scripts/run.mjs py scripts/publish/post-threads.py episodes/ep02-meta-muse-10min/episode.json --youtube-url https://youtu.be/fIqwgBrZFFI --mode text
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

from common import build_publish_payload, emit_result, load_env_local, refuse_inside_agent_run, require_env, set_env_local_value

THREADS_API = "https://graph.threads.net/v1.0"


def get_json(url: str) -> dict:
    try:
        with urllib.request.urlopen(url, timeout=35) as resp:
            return json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as err:
        body = err.read().decode("utf-8", errors="replace")
        raise RuntimeError(f"Threads GET HTTP {err.code}: {body}") from err


def post_form(url: str, params: dict[str, str]) -> dict:
    data = urllib.parse.urlencode(params).encode("utf-8")
    req = urllib.request.Request(url, data=data, method="POST")
    try:
        with urllib.request.urlopen(req, timeout=45) as resp:
            return json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as err:
        body = err.read().decode("utf-8", errors="replace")
        raise RuntimeError(f"Threads POST HTTP {err.code}: {body}") from err


def resolve_user_id(env: dict[str, str], token: str) -> str:
    uid = env.get("THREADS_USER_ID", "").strip()
    if uid:
        return uid
    me = get_json(f"{THREADS_API}/me?fields=id,username&access_token={urllib.parse.quote(token)}")
    return str(me["id"])


def stage_temp_drive_video(env: dict[str, str], video_path: Path) -> tuple[object, str, str]:
    """Upload Shorts MP4 temporarily to Google Drive and return (drive_service, file_id, direct_https_url)."""
    from googleapiclient.discovery import build
    from googleapiclient.http import MediaFileUpload
    from upload_gdrive_helper import get_google_creds

    creds = get_google_creds(env, "drive")
    drive = build("drive", "v3", credentials=creds)

    metadata = {"name": f"tmp-threads-{int(time.time())}-{video_path.name}"}
    folder_id = env.get("GOOGLE_DRIVE_REVIEW_FOLDER_ID", "").strip()
    if folder_id:
        metadata["parents"] = [folder_id]

    media = MediaFileUpload(str(video_path), mimetype="video/mp4", resumable=True)
    created = drive.files().create(body=metadata, media_body=media, fields="id").execute()
    file_id = created["id"]

    # Temporary public reader link so Meta Threads server can fetch the MP4
    drive.permissions().create(
        fileId=file_id,
        body={"type": "anyone", "role": "reader"},
    ).execute()

    direct_url = f"https://drive.google.com/uc?export=download&id={file_id}"
    return drive, file_id, direct_url


def wait_container_finished(creation_id: str, token: str, timeout_sec: int = 120) -> None:
    deadline = time.time() + timeout_sec
    while time.time() < deadline:
        st = get_json(
            f"{THREADS_API}/{creation_id}?fields=status,error_message&access_token={urllib.parse.quote(token)}"
        )
        status = st.get("status", "")
        if status == "FINISHED":
            return
        if status in ("ERROR", "EXPIRED"):
            raise RuntimeError(f"Threads 影片處理失敗 ({status}): {st.get('error_message', st)}")
        time.sleep(4)
    raise RuntimeError(f"Threads 影片轉碼逾時（>{timeout_sec}s）")


def publish_threads_reply(user_id: str, token: str, parent_id: str, youtube_url: str) -> str:
    reply_text = (
        f"📺 完整高畫質 YouTube 實機教學（附中英雙語字幕＋章節時間軸）：\n"
        f"{youtube_url}\n\n"
        f"⚡ 歡迎追蹤「AI 條條通」，十分鐘搞懂最新免費 AI 與防雷設定！"
    )[:500]
    c = post_form(
        f"{THREADS_API}/{user_id}/threads",
        {
            "media_type": "TEXT",
            "text": reply_text,
            "reply_to_id": parent_id,
            "access_token": token,
        },
    )
    creation_id = c["id"]
    # Wait briefly so Meta indexes the reply container before publishing
    last_err: Exception | None = None
    for wait_sec in (4, 6, 8):
        time.sleep(wait_sec)
        try:
            pub = post_form(
                f"{THREADS_API}/{user_id}/threads_publish",
                {
                    "creation_id": creation_id,
                    "access_token": token,
                },
            )
            return str(pub.get("id", ""))
        except Exception as exc:
            last_err = exc
    raise RuntimeError(f"回覆容器發布重試失敗：{last_err}")


def publish_video_post(env: dict[str, str], user_id: str, token: str, shorts_path: Path, caption: str, youtube_url: str) -> dict:
    drive, tmp_fid, direct_url = stage_temp_drive_video(env, shorts_path)
    try:
        container = post_form(
            f"{THREADS_API}/{user_id}/threads",
            {
                "media_type": "VIDEO",
                "video_url": direct_url,
                "text": caption[:500],
                "access_token": token,
            },
        )
        creation_id = container["id"]
        wait_container_finished(creation_id, token, timeout_sec=120)
        published = post_form(
            f"{THREADS_API}/{user_id}/threads_publish",
            {
                "creation_id": creation_id,
                "access_token": token,
            },
        )
        post_id = str(published.get("id", ""))
    finally:
        # Always clean up temporary Drive file immediately!
        try:
            drive.files().delete(fileId=tmp_fid).execute()
        except Exception:
            pass

    reply_id = ""
    reply_warn = ""
    if post_id and youtube_url:
        time.sleep(8)
        try:
            reply_id = publish_threads_reply(user_id, token, post_id, youtube_url)
        except Exception as exc:
            reply_warn = f"主短片已發布，但自動回覆連結失敗：{exc}"

    return {
        "mode": "video",
        "threads_post_id": post_id,
        "threads_reply_id": reply_id,
        "reply_warning": reply_warn,
        "text_preview": caption[:500],
    }


def publish_text_post(user_id: str, token: str, full_text: str) -> dict:
    container = post_form(
        f"{THREADS_API}/{user_id}/threads",
        {
            "media_type": "TEXT",
            "text": full_text[:500],
            "access_token": token,
        },
    )
    published = post_form(
        f"{THREADS_API}/{user_id}/threads_publish",
        {
            "creation_id": container["id"],
            "access_token": token,
        },
    )
    return {
        "mode": "text",
        "threads_post_id": str(published.get("id", "")),
        "text_preview": full_text[:500],
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="Publish 9:16 Short Video (or Text fallback) + Self-Reply YouTube Link to Threads")
    parser.add_argument("episode_json", nargs="?", type=Path)
    parser.add_argument("--youtube-url", default="")
    parser.add_argument("--mode", choices=["auto", "video", "text"], default="auto")
    parser.add_argument("--reply-to", default="", help="Post a YouTube link reply directly under an existing Threads post_id")
    parser.add_argument("--whoami", action="store_true", help="Verify Threads token and print user ID & handle")
    parser.add_argument("--refresh", action="store_true", help="Refresh 60-day long-lived Threads access token")
    args = parser.parse_args()

    env = load_env_local()
    token = require_env(env, "THREADS_ACCESS_TOKEN")

    if args.whoami:
        me = get_json(f"{THREADS_API}/me?fields=id,username&access_token={urllib.parse.quote(token)}")
        print(json.dumps({"threads_account": me}, ensure_ascii=False, indent=2))
        return

    if args.refresh:
        refreshed = get_json(
            f"https://graph.threads.net/refresh_access_token?grant_type=th_refresh_token&access_token={urllib.parse.quote(token)}"
        )
        new_token = str(refreshed.get("access_token", "")).strip()
        if not new_token:
            raise SystemExit(f"❌ Threads token 續期失敗：{refreshed}")
        # Persist the new long-lived token (previously it was printed and lost)
        set_env_local_value("THREADS_ACCESS_TOKEN", new_token)
        set_env_local_value("THREADS_TOKEN_REFRESHED_AT", dt.datetime.now().isoformat(timespec="seconds"))
        emit_result(
            {
                "refreshed": True,
                "saved_to_env_local": True,
                "expires_in_days": round(refreshed.get("expires_in", 0) / 86400, 1),
            }
        )
        return

    refuse_inside_agent_run("發文到 Threads")
    if args.reply_to:
        if not args.youtube_url:
            raise SystemExit("Usage: post-threads.py --reply-to <post_id> --youtube-url <url>")
        user_id = resolve_user_id(env, token)
        rid = publish_threads_reply(user_id, token, args.reply_to, args.youtube_url)
        print(json.dumps({"reply_to": args.reply_to, "threads_reply_id": rid}, ensure_ascii=False, indent=2))
        return

    if not args.episode_json or not args.youtube_url:
        raise SystemExit("Usage: post-threads.py <episode.json> --youtube-url <url> [--mode auto|video|text] | --whoami | --refresh")

    user_id = resolve_user_id(env, token)
    payload = build_publish_payload(args.episode_json.resolve())
    shorts_path = Path(payload["shorts_path"]) if payload.get("shorts_path") else None

    use_video = args.mode == "video" or (args.mode == "auto" and shorts_path and shorts_path.exists())
    if use_video and shorts_path and shorts_path.exists():
        # Anti-throttling video caption (no external URL in main post; URL goes into self-reply!)
        video_caption = (
            f"🔥 AI 條條通｜{payload['title']}\n\n"
            f"45 秒精華快看（附中英雙語字幕）👆\n"
            f"👇 完整高畫質實機教學連結放在下方第一則回覆！"
        )
        try:
            res = publish_video_post(env, user_id, token, shorts_path, video_caption, args.youtube_url)
            emit_result(res)
            return
        except Exception as exc:
            if args.mode == "video":
                raise
            # Graceful fallback to TEXT post so auto-publish never breaks
            full_text = f"{payload['threads_intro']}\n{args.youtube_url}"[:500]
            res = publish_text_post(user_id, token, full_text)
            res["video_fallback_reason"] = str(exc)[:240]
            emit_result(res)
            return

    full_text = f"{payload['threads_intro']}\n{args.youtube_url}"[:500]
    res = publish_text_post(user_id, token, full_text)
    emit_result(res)


if __name__ == "__main__":
    main()
