#!/usr/bin/env python3
"""
Stage 9A: Upload approved 10-minute 1080p MP4 + thumbnail + chapters to YouTube
via YouTube Data API v3 (resumable upload).

Usage:
  .venv/bin/python scripts/publish/upload-youtube.py episodes/ep02-meta-muse-10min/episode.json [--privacy=unlisted|public]
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

from common import build_publish_payload, emit_result, load_env_local, refuse_inside_agent_run, sanitize_youtube_text
from upload_gdrive_helper import get_google_creds


def print_bound_channel(youtube) -> dict:
    res = youtube.channels().list(part="snippet", mine=True).execute()
    items = res.get("items", [])
    if not items:
        return {"channel_title": "(未找到頻道)", "channel_id": "", "custom_url": ""}
    ch = items[0]
    sn = ch.get("snippet", {})
    return {
        "channel_title": sn.get("title", ""),
        "channel_id": ch.get("id", ""),
        "custom_url": sn.get("customUrl", ""),
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="Upload approved episode to YouTube or rebind channel")
    parser.add_argument("episode_json", nargs="?", type=Path)
    parser.add_argument("--privacy", choices=["private", "unlisted", "public"], default="")
    parser.add_argument("--reauth", action="store_true", help="Clear old YouTube token and pick a new channel")
    parser.add_argument("--login-hint", default="", help="Pre-select target Google account email")
    parser.add_argument("--no-browser", action="store_true", help="Do not auto-open default browser (for Incognito login)")
    parser.add_argument("--whoami", action="store_true", help="Show currently bound YouTube channel")
    parser.add_argument("--set-thumbnail", default="", help="Upload thumbnail only to an existing video_id")
    parser.add_argument("--shorts", action="store_true", help="Upload 9:16 vertical Shorts MP4 instead of main video")
    parser.add_argument("--main-video-url", default="", help="Full YouTube video URL to link in the Short description")
    args = parser.parse_args()
    if not (args.reauth or args.whoami):
        refuse_inside_agent_run("上傳 YouTube")

    env = load_env_local()
    from googleapiclient.discovery import build
    from googleapiclient.http import MediaFileUpload

    if args.reauth or args.whoami:
        creds = get_google_creds(
            env,
            "youtube",
            force_reauth=args.reauth,
            login_hint=args.login_hint,
            open_browser=not args.no_browser,
        )
        youtube = build("youtube", "v3", credentials=creds)
        info = print_bound_channel(youtube)
        print(json.dumps({"bound_youtube_channel": info}, ensure_ascii=False, indent=2))
        return

    if not args.episode_json:
        raise SystemExit("Usage: upload-youtube.py <episode.json> [--privacy=unlisted|public] | --reauth | --whoami")

    privacy = args.privacy or env.get("YOUTUBE_DEFAULT_PRIVACY", "unlisted")
    category_id = env.get("YOUTUBE_CATEGORY_ID", "28")
    payload = build_publish_payload(args.episode_json.resolve())

    creds = get_google_creds(env, "youtube")
    youtube = build("youtube", "v3", credentials=creds)

    if args.set_thumbnail:
        if not payload["thumbnail_path"]:
            raise SystemExit("❌ 找不到封面圖檔案")
        youtube.thumbnails().set(
            videoId=args.set_thumbnail,
            media_body=MediaFileUpload(payload["thumbnail_path"], mimetype="image/png"),
        ).execute()
        emit_result({"video_id": args.set_thumbnail, "thumbnail_uploaded": True})
        return

    if args.shorts:
        shorts_str = payload.get("shorts_path", "")
        video_path = Path(shorts_str) if shorts_str else Path()
        if not shorts_str or not video_path.exists():
            raise SystemExit(f"❌ 找不到 9:16 Shorts 短片：{payload.get('episode_id')}")
        import re

        base_title = payload["title"].split("｜")[0].strip()
        base_title = re.sub(r"\s*(?:【[^】]*字幕[^】]*】|（AI\s*條條通）)\s*", "", base_title).strip()
        short_title = f"{base_title[:84]} #Shorts"
        main_line = (
            f"👇 完整高畫質實機教學看這裡：\n{args.main_video_url}\n\n"
            if args.main_video_url
            else ""
        )
        short_desc = (
            f"{main_line}"
            f"{payload['title']}\n\n"
            f"⚡ 訂閱「AI 條條通」，十分鐘讓你了解最新的 AI 與必鎖隱私安全設定！\n"
            f"#Shorts #AI條條通 #AI教學 #AI工具"
        )
        upload_title = sanitize_youtube_text(short_title, 100)
        upload_desc = sanitize_youtube_text(short_desc, 5000, by_bytes=True)
        upload_tags = list(dict.fromkeys(["Shorts", "YouTube Shorts"] + payload["tags"]))[:15]
    else:
        video_path = Path(payload["video_path"])
        if not video_path.exists():
            raise SystemExit(f"❌ 找不到成片：{video_path}")
        upload_title = payload["title"]
        upload_desc = payload["description"]
        upload_tags = payload["tags"]

    body = {
        "snippet": {
            "title": upload_title,
            "description": upload_desc,
            "tags": upload_tags,
            "categoryId": category_id,
            "defaultLanguage": "zh-Hant",
            "defaultAudioLanguage": "zh-TW",
        },
        "status": {
            "privacyStatus": privacy,
            "selfDeclaredMadeForKids": False,
            # AI 合成內容揭露（聲音克隆 TTS / AI 生成畫面）；可在 episode.json 的 "publish": {"containsSyntheticMedia": false} 關閉
            "containsSyntheticMedia": payload.get("contains_synthetic_media", True),
        },
    }

    media = MediaFileUpload(str(video_path), chunksize=8 * 1024 * 1024, resumable=True, mimetype="video/mp4")
    request = youtube.videos().insert(part="snippet,status", body=body, media_body=media)

    response = None
    while response is None:
        # num_retries: exponential backoff on 5xx / network errors instead of failing the whole job
        status, response = request.next_chunk(num_retries=5)
        if status:
            label = "YouTube Shorts" if args.shorts else "YouTube"
            print(f"Uploading {label}... {int(status.progress() * 100)}%", flush=True)

    video_id = response["id"]
    thumb_ok = False
    thumb_warn = ""
    if not args.shorts and payload["thumbnail_path"]:
        try:
            youtube.thumbnails().set(
                videoId=video_id,
                media_body=MediaFileUpload(payload["thumbnail_path"], mimetype="image/png"),
            ).execute(num_retries=3)
            thumb_ok = True
        except Exception as exc:
            thumb_warn = (
                "自訂封面尚未套用（需先到 https://www.youtube.com/verify 完成頻道手機號碼驗證解鎖中級功能）："
                f"{exc}"
            )

    out = {
        "video_id": video_id,
        "is_shorts": bool(args.shorts),
        "youtube_url": f"https://youtube.com/shorts/{video_id}" if args.shorts else f"https://youtu.be/{video_id}",
        "privacy": privacy,
        "title": upload_title,
        "thumbnail_uploaded": thumb_ok,
        "thumbnail_warning": thumb_warn,
        "contains_synthetic_media": body["status"]["containsSyntheticMedia"],
    }
    emit_result(out)


if __name__ == "__main__":
    main()
