#!/usr/bin/env python3
"""
YouTube & Local Episode Title Manager (AI 條條通).

List all live YouTube channel videos and local episodes, lint titles against the
channel's search-first naming rules, and safely update titles either locally
(YOUTUBE_PUBLISH_PACK.md + episode.json + pending-jobs.json) or live on YouTube
via YouTube Data API v3 (`videos.update`, preserving description/tags/categoryId).

Usage:
  .venv/bin/python scripts/publish/update-youtube-title.py --list
  .venv/bin/python scripts/publish/update-youtube-title.py --list --json
  .venv/bin/python scripts/publish/update-youtube-title.py --auth
  .venv/bin/python scripts/publish/update-youtube-title.py --episode ep12-meta-muse-video-2 --title "Meta Muse Video 2 教學：..." --local-only
  .venv/bin/python scripts/publish/update-youtube-title.py --video-id y43HdgN77PE --title "OpenAI Skydive 語音操控電腦教學：..." [--episode ep10-openai-skydive] [--dry-run]
  .venv/bin/python scripts/publish/update-youtube-title.py --batch retitle-plan.json [--dry-run]
"""
from __future__ import annotations

import argparse
import json
import re
from pathlib import Path
from typing import Any

from common import (
    PROJECT_ROOT,
    build_publish_payload,
    emit_result,
    load_env_local,
    sanitize_youtube_text,
    update_json,
    write_json_atomic,
)
from upload_gdrive_helper import get_google_creds

JOBS_FILE = PROJECT_ROOT / ".auth" / "pending-jobs.json"
YOUTUBE_MANAGE_TOKEN = PROJECT_ROOT / ".auth" / "google-youtube_manage-token.json"

BANNED_TITLE_PHRASES = (
    "先震撼",
    "後冷靜",
    "三盆冷水",
    "全網震撼",
    "太誇張",
    "快廢了",
    "智商稅",
)


def visual_width(text: str) -> float:
    """Estimate CJK-equivalent display width (ASCII = 0.5, fullwidth/CJK = 1.0)."""
    return sum(0.5 if ord(ch) < 128 else 1.0 for ch in text)


def lint_title(title: str) -> list[str]:
    """Check title against CK's search-first rules. Returns list of non-blocking warnings."""
    warns: list[str] = []
    t = (title or "").strip()
    if not t:
        return ["標題不能為空"]
    for bad in BANNED_TITLE_PHRASES:
        if bad in t:
            warns.append(f"含無搜尋價值的框架／情緒詞「{bad}」")
    if re.match(r"^(?:ep\d+|【|\[|倒數|不用碰|盯螢幕|連\s)", t, re.I):
        warns.append("開頭不是工具名，建議把具體工具／產品名放最前面")
    core = re.sub(r"\s*#Shorts$", "", t, flags=re.I).strip()
    width = visual_width(core)
    if width > 36:
        warns.append(f"標題偏長（約 {int(round(width))} 個中文字寬，建議精簡在 34 字寬內）")
    if "【中英雙語字幕】" in t or "（AI 條條通）" in t:
        warns.append("尾綴可省去【中英雙語字幕】或（AI 條條通）讓重點更聚焦")
    return warns


def resolve_episode_dir(episode_arg: str) -> Path:
    """Resolve an episode slug or episode.json path safely under episodes/."""
    raw = Path(episode_arg)
    if raw.is_file() and raw.name == "episode.json":
        ep_dir = raw.parent.resolve()
    elif (PROJECT_ROOT / episode_arg).is_file():
        ep_dir = (PROJECT_ROOT / episode_arg).parent.resolve()
    else:
        ep_dir = (PROJECT_ROOT / "episodes" / episode_arg).resolve()
    episodes_root = (PROJECT_ROOT / "episodes").resolve()
    try:
        ep_dir.relative_to(episodes_root)
    except ValueError as exc:
        raise ValueError(f"無效的集數路徑（必須在 episodes/ 底下）：{episode_arg}") from exc
    if not (ep_dir / "episode.json").exists():
        raise FileNotFoundError(f"找不到集數設定檔：{ep_dir / 'episode.json'}")
    return ep_dir


def replace_pack_primary_title(md: str, new_title: str) -> tuple[str, bool]:
    """Replace the primary title inside YOUTUBE_PUBLISH_PACK.md (supports v2 and legacy formats)."""
    m_v2 = re.search(r"(##\s*🎯\s*主標題[^\n]*\n+`)([^`]+)(`)", md)
    if m_v2:
        updated = md[: m_v2.start(2)] + new_title + md[m_v2.end(2) :]
        return updated, True

    m_legacy = re.search(r"(1\.\s*\*\*.*?\*\*\s*`)([^`]+)(`)", md)
    if m_legacy:
        updated = md[: m_legacy.start(2)] + new_title + md[m_legacy.end(2) :]
        return updated, True

    return md, False


def update_local_episode_title(
    episode_arg: str,
    new_title: str,
    dry_run: bool = False,
    jobs_file: Path = JOBS_FILE,
) -> dict[str, Any]:
    """Update episode.json, YOUTUBE_PUBLISH_PACK.md, and any pending Telegram review job."""
    clean_title = sanitize_youtube_text(new_title.strip(), 100)
    if not clean_title:
        raise ValueError("新標題不能為空")

    ep_dir = resolve_episode_dir(episode_arg)
    ep_json_path = ep_dir / "episode.json"
    pack_path = ep_dir / "YOUTUBE_PUBLISH_PACK.md"

    ep_data = json.loads(ep_json_path.read_text(encoding="utf-8"))
    ep_id = ep_data.get("id", ep_dir.name)
    old_ep_title = ep_data.get("title", "")

    old_pack_title = ""
    pack_updated = False
    pack_md_new = ""
    if pack_path.exists():
        md = pack_path.read_text(encoding="utf-8")
        m_prev = re.search(r"##\s*🎯\s*主標題[^\n]*\n+`([^`]+)`", md) or re.search(
            r"1\.\s*\*\*.*?\*\*\s*`([^`]+)`", md
        )
        old_pack_title = m_prev.group(1).strip() if m_prev else ""
        pack_md_new, pack_updated = replace_pack_primary_title(md, clean_title)

    jobs_updated = 0
    if not dry_run:
        ep_data["title"] = clean_title
        write_json_atomic(ep_json_path, ep_data)
        if pack_path.exists() and pack_updated:
            pack_path.write_text(pack_md_new, encoding="utf-8")
        if jobs_file.exists():
            def mut_jobs(jobs: dict) -> int:
                cnt = 0
                for job in jobs.values():
                    if job.get("episode_id") == ep_id and job.get("status") == "pending":
                        job["title"] = clean_title
                        cnt += 1
                return cnt

            jobs_updated = update_json(jobs_file, {}, mut_jobs)

    return {
        "episode": ep_dir.name,
        "episode_id": ep_id,
        "old_title": old_pack_title or old_ep_title,
        "new_title": clean_title,
        "episode_json_updated": True,
        "publish_pack_updated": pack_updated,
        "pending_jobs_updated": jobs_updated,
        "warnings": lint_title(clean_title),
        "dry_run": dry_run,
    }


def list_local_episodes() -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    episodes_root = PROJECT_ROOT / "episodes"
    for p in sorted(episodes_root.glob("*/episode.json")):
        ep = json.loads(p.read_text(encoding="utf-8"))
        pl = build_publish_payload(p.resolve())
        pack = p.parent / "YOUTUBE_PUBLISH_PACK.md"
        title = pl.get("title", ep.get("title", ""))
        rows.append(
            {
                "slug": p.parent.name,
                "episode_id": ep.get("id", p.parent.name),
                "title": title,
                "episode_json_title": ep.get("title", ""),
                "has_publish_pack": pack.exists(),
                "warnings": lint_title(title),
            }
        )
    return rows


def get_youtube_read_client(env: dict[str, str]):
    from googleapiclient.discovery import build

    creds = get_google_creds(env, "youtube", open_browser=False)
    return build("youtube", "v3", credentials=creds, cache_discovery=False)


def get_youtube_write_client(env: dict[str, str], allow_browser: bool = True):
    """Obtain YouTube client with `youtube.force-ssl` write permission (videos.update)."""
    from googleapiclient.discovery import build

    if not YOUTUBE_MANAGE_TOKEN.exists() and not allow_browser:
        raise RuntimeError(
            "尚未授權 YouTube 標題修改權限（youtube.force-ssl）。"
            "請先在電腦執行一次 `npm run auth:youtube:edit` 完成 Google 授權，之後即可從電腦或 Telegram 直接修改線上標題。"
        )
    creds = get_google_creds(env, "youtube_manage", open_browser=allow_browser)
    return build("youtube", "v3", credentials=creds, cache_discovery=False)


def list_youtube_videos(youtube, limit: int = 50) -> dict[str, Any]:
    """Fetch uploads from the bound YouTube channel."""
    ch = youtube.channels().list(part="snippet,contentDetails", mine=True).execute()
    items = ch.get("items", [])
    if not items:
        return {"channel": "", "videos": []}
    channel_title = items[0].get("snippet", {}).get("title", "")
    uploads_id = items[0]["contentDetails"]["relatedPlaylists"]["uploads"]

    video_ids: list[str] = []
    page_token = None
    while len(video_ids) < limit:
        batch_size = min(50, limit - len(video_ids))
        res = (
            youtube.playlistItems()
            .list(part="contentDetails", playlistId=uploads_id, maxResults=batch_size, pageToken=page_token)
            .execute()
        )
        video_ids.extend(i["contentDetails"]["videoId"] for i in res.get("items", []))
        page_token = res.get("nextPageToken")
        if not page_token:
            break

    videos: list[dict[str, Any]] = []
    for i in range(0, len(video_ids), 50):
        chunk = video_ids[i : i + 50]
        vres = youtube.videos().list(
            part="snippet,status,contentDetails,statistics",
            id=",".join(chunk),
        ).execute()
        for v in vres.get("items", []):
            title = v.get("snippet", {}).get("title", "")
            duration = v.get("contentDetails", {}).get("duration", "")
            is_short = "#shorts" in title.lower() or bool(re.fullmatch(r"PT(?:\d+S|1M)", duration))
            videos.append(
                {
                    "video_id": v["id"],
                    "title": title,
                    "is_shorts": is_short,
                    "duration": duration,
                    "privacy": v.get("status", {}).get("privacyStatus", ""),
                    "views": int(v.get("statistics", {}).get("viewCount", 0) or 0),
                    "published_at": v.get("snippet", {}).get("publishedAt", ""),
                    "url": f"https://youtube.com/shorts/{v['id']}" if is_short else f"https://youtu.be/{v['id']}",
                    "warnings": lint_title(title),
                }
            )
    return {"channel": channel_title, "videos": videos}


def update_youtube_video_title(
    youtube,
    video_id: str,
    new_title: str,
    dry_run: bool = False,
) -> dict[str, Any]:
    """Safely update a live YouTube video's title while preserving description, tags, categoryId, and languages."""
    clean_title = sanitize_youtube_text(new_title.strip(), 100)
    if not clean_title:
        raise ValueError("新標題不能為空")

    res = youtube.videos().list(part="snippet", id=video_id).execute()
    items = res.get("items", [])
    if not items:
        raise ValueError(f"找不到 YouTube 影片：{video_id}")

    snippet = dict(items[0].get("snippet", {}))
    old_title = snippet.get("title", "")

    update_snippet: dict[str, Any] = {
        "title": clean_title,
        "description": snippet.get("description", ""),
        "categoryId": snippet.get("categoryId", "28"),
    }
    for optional_key in ("tags", "defaultLanguage", "defaultAudioLanguage"):
        if optional_key in snippet and snippet[optional_key] is not None:
            update_snippet[optional_key] = snippet[optional_key]

    if not dry_run:
        youtube.videos().update(
            part="snippet",
            body={"id": video_id, "snippet": update_snippet},
        ).execute(num_retries=3)

    return {
        "video_id": video_id,
        "old_title": old_title,
        "new_title": clean_title,
        "preserved_category_id": update_snippet["categoryId"],
        "preserved_tags_count": len(update_snippet.get("tags", [])),
        "warnings": lint_title(clean_title),
        "dry_run": dry_run,
        "url": f"https://youtu.be/{video_id}",
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="List and update YouTube & local episode titles")
    parser.add_argument("--list", action="store_true", help="List live YouTube videos and local episodes")
    parser.add_argument("--limit", type=int, default=50, help="Max YouTube videos to fetch with --list")
    parser.add_argument("--json", action="store_true", help="Emit JSON output (for scripts / Telegram bot)")
    parser.add_argument("--auth", action="store_true", help="Authorize YouTube title editing (youtube.force-ssl)")
    parser.add_argument("--login-hint", default="", help="Optional Google account email for --auth")
    parser.add_argument("--no-browser", action="store_true", help="Disable opening browser during OAuth")
    parser.add_argument("--video-id", default="", help="Live YouTube video ID to rename")
    parser.add_argument("--episode", default="", help="Local episode slug or episode.json path to sync")
    parser.add_argument("--title", default="", help="New title")
    parser.add_argument("--local-only", action="store_true", help="Update local files only (do not call YouTube API)")
    parser.add_argument("--batch", type=Path, help="JSON file with list of {video_id?, episode?, title} entries")
    parser.add_argument("--dry-run", action="store_true", help="Preview changes without modifying YouTube or files")
    args = parser.parse_args()

    env = load_env_local()

    if args.auth:
        creds = get_google_creds(
            env,
            "youtube_manage",
            force_reauth=True,
            login_hint=args.login_hint,
            open_browser=not args.no_browser,
        )
        from googleapiclient.discovery import build

        yt = build("youtube", "v3", credentials=creds, cache_discovery=False)
        ch = yt.channels().list(part="snippet", mine=True).execute()
        name = ch.get("items", [{}])[0].get("snippet", {}).get("title", "")
        emit_result({"authorized": True, "scope": "youtube.force-ssl", "channel": name})
        return

    if args.list:
        local_eps = list_local_episodes()
        yt_data: dict[str, Any] = {"channel": "", "videos": [], "error": ""}
        try:
            yt_read = get_youtube_read_client(env)
            yt_data = list_youtube_videos(yt_read, limit=args.limit)
        except Exception as exc:
            yt_data["error"] = str(exc)

        out = {"youtube": yt_data, "local_episodes": local_eps}
        if args.json:
            emit_result(out)
            return

        print(f"📺 YouTube 頻道：{yt_data.get('channel') or '(未讀取)'}（共 {len(yt_data.get('videos', []))} 支）")
        if yt_data.get("error"):
            print(f"⚠️ YouTube 讀取失敗：{yt_data['error']}")
        for idx, v in enumerate(yt_data.get("videos", []), 1):
            kind = "Shorts" if v["is_shorts"] else "長片  "
            warn = f" ⚠️ {', '.join(v['warnings'])}" if v["warnings"] else " ✅"
            print(f"{idx:2d}. [{kind}] {v['video_id']} ({v['views']:>4d}次) {v['title']}{warn}")

        print(f"\n📁 本機集數（共 {len(local_eps)} 集）")
        for idx, ep in enumerate(local_eps, 1):
            warn = f" ⚠️ {', '.join(ep['warnings'])}" if ep["warnings"] else " ✅"
            print(f"{idx:2d}. {ep['slug']}: {ep['title']}{warn}")
        return

    if args.batch:
        entries = json.loads(args.batch.read_text(encoding="utf-8"))
        if not isinstance(entries, list):
            raise SystemExit("❌ --batch JSON 必須是陣列：[{\"video_id\": ..., \"episode\": ..., \"title\": ...}]")
        need_yt_write = any(e.get("video_id") for e in entries) and not args.local_only
        yt_client = None
        if need_yt_write:
            yt_client = (
                get_youtube_read_client(env)
                if args.dry_run
                else get_youtube_write_client(env, allow_browser=not args.no_browser)
            )
        results = []
        for item in entries:
            title = str(item.get("title", "")).strip()
            vid = str(item.get("video_id", "")).strip()
            ep = str(item.get("episode", "")).strip()
            row: dict[str, Any] = {"title": title}
            if vid and not args.local_only:
                row["youtube"] = update_youtube_video_title(yt_client, vid, title, dry_run=args.dry_run)
            if ep:
                row["local"] = update_local_episode_title(ep, title, dry_run=args.dry_run)
            results.append(row)
        emit_result({"dry_run": args.dry_run, "updated_count": len(results), "results": results})
        return

    if not args.title or (not args.video_id and not args.episode):
        raise SystemExit(
            "用法：\n"
            "  --list [--json]\n"
            "  --auth\n"
            "  --video-id <ID> --title \"<新標題>\" [--episode <slug>] [--dry-run]\n"
            "  --episode <slug> --title \"<新標題>\" --local-only [--dry-run]\n"
            "  --batch <plan.json> [--dry-run]"
        )

    result: dict[str, Any] = {"dry_run": args.dry_run}
    if args.video_id and not args.local_only:
        yt_client = (
            get_youtube_read_client(env)
            if args.dry_run
            else get_youtube_write_client(env, allow_browser=not args.no_browser)
        )
        result["youtube"] = update_youtube_video_title(yt_client, args.video_id, args.title, dry_run=args.dry_run)
    if args.episode:
        result["local"] = update_local_episode_title(args.episode, args.title, dry_run=args.dry_run)
    emit_result(result)


if __name__ == "__main__":
    main()
