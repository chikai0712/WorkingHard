#!/usr/bin/env python3
"""
One-command Review Submitter:
  1. Uploads rendered 10-min MP4 + Thumbnail to Google Drive review folder
  2. Pushes Telegram approval card with Drive preview URL + Inline Approve/Reject buttons

Usage:
  .venv/bin/python scripts/publish/submit-for-review.py episodes/ep02-meta-muse-10min/episode.json
"""
from __future__ import annotations

import subprocess
import sys
from pathlib import Path

from common import get_py_bin, run_json_step, utf8_subprocess_env

PUBLISH_DIR = Path(__file__).resolve().parent


def main() -> None:
    if len(sys.argv) < 2:
        raise SystemExit("Usage: submit-for-review.py <episode.json>")
    ep_json = str(Path(sys.argv[1]).resolve())
    py_bin = get_py_bin()

    print("☁️ Step 1/2: 上傳成片與封面至 Google Drive 審片匣...")
    try:
        info = run_json_step([py_bin, str(PUBLISH_DIR / "upload-gdrive.py"), ep_json])
    except RuntimeError as exc:
        print(f"❌ Google Drive 上傳失敗：{exc}")
        sys.exit(1)

    drive_url = info.get("video_preview_url", "")
    drive_file_id = info.get("video_file_id", "")
    thumb_file_id = info.get("thumbnail_file_id", "")
    print(f"✅ Google Drive 預覽連結：{drive_url}")

    print("📱 Step 2/2: 推送審核按鈕卡片到你的 Telegram...")
    cmd = [
        py_bin,
        str(PUBLISH_DIR / "telegram-approval-bot.py"),
        "--send",
        ep_json,
        "--drive-url",
        drive_url,
        "--drive-file-id",
        drive_file_id,
    ]
    if thumb_file_id:
        cmd += ["--thumb-file-id", thumb_file_id]
    subprocess.run(cmd, check=True, env=utf8_subprocess_env())
    print("🎉 送審完成！請打開手機 Telegram 預覽影片並點擊核准按鈕。")


if __name__ == "__main__":
    main()
