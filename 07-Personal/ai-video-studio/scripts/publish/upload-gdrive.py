#!/usr/bin/env python3
"""
Stage 7: Upload rendered video + thumbnail to Google Drive review folder
and return a shareable preview URL for mobile review via Telegram.

Dependencies (install once in .venv):
  .venv/bin/pip install google-api-python-client google-auth-oauthlib

Usage:
  .venv/bin/python scripts/publish/upload-gdrive.py episodes/ep02-meta-muse-10min/episode.json
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

from common import build_publish_payload, emit_result, load_env_local
from upload_gdrive_helper import get_google_creds


def upload_file(service, file_path: Path, folder_id: str, mime_type: str) -> dict:
    from googleapiclient.http import MediaFileUpload

    metadata = {"name": file_path.name}
    if folder_id:
        metadata["parents"] = [folder_id]
    media = MediaFileUpload(str(file_path), mimetype=mime_type, resumable=True)
    created = (
        service.files()
        .create(body=metadata, media_body=media, fields="id, name, webViewLink")
        .execute()
    )
    return created


def get_or_create_review_folder(service, folder_id: str) -> str:
    if folder_id:
        return folder_id
    q = "name = 'AI-Video-Studio-審片匣' and mimeType = 'application/vnd.google-apps.folder' and trashed = false"
    found = service.files().list(q=q, spaces="drive", fields="files(id, name)").execute().get("files", [])
    if found:
        return found[0]["id"]
    created = (
        service.files()
        .create(
            body={"name": "AI-Video-Studio-審片匣", "mimeType": "application/vnd.google-apps.folder"},
            fields="id",
        )
        .execute()
    )
    return created["id"]


def delete_files(service, file_ids: list[str]) -> list[dict]:
    results = []
    for fid in file_ids:
        fid = fid.strip()
        if not fid:
            continue
        try:
            service.files().delete(fileId=fid).execute()
            results.append({"file_id": fid, "deleted": True})
        except Exception as exc:
            results.append({"file_id": fid, "deleted": False, "error": str(exc)})
    return results


def main() -> None:
    if len(sys.argv) < 2:
        raise SystemExit("Usage: upload-gdrive.py <episode.json> | --delete <file_id> ... | --reauth | --whoami")

    env = load_env_local()
    from googleapiclient.discovery import build

    if sys.argv[1] == "--reauth":
        creds = get_google_creds(env, "drive", force_reauth=True)
        drive = build("drive", "v3", credentials=creds)
        about = drive.about().get(fields="user(displayName,emailAddress)").execute()
        print(json.dumps({"reauthenticated": True, "user": about.get("user", {})}, ensure_ascii=False, indent=2))
        return

    creds = get_google_creds(env, "drive")
    drive = build("drive", "v3", credentials=creds)

    if sys.argv[1] == "--whoami":
        about = drive.about().get(fields="user(displayName,emailAddress)").execute()
        print(json.dumps({"user": about.get("user", {})}, ensure_ascii=False, indent=2))
        return

    if sys.argv[1] == "--delete":
        fids = sys.argv[2:]
        res = delete_files(drive, fids)
        emit_result({"deleted_files": res})
        return

    folder_id = env.get("GOOGLE_DRIVE_REVIEW_FOLDER_ID", "").strip()
    payload = build_publish_payload(Path(sys.argv[1]).resolve())
    video_path = Path(payload["video_path"])
    if not video_path.exists():
        raise SystemExit(f"❌ 找不到成片：{video_path}")

    folder_id = get_or_create_review_folder(drive, folder_id)

    vid = upload_file(drive, video_path, folder_id, "video/mp4")
    result = {
        "episode_id": payload["episode_id"],
        "video_file_id": vid["id"],
        "video_preview_url": vid["webViewLink"],
    }

    if payload["thumbnail_path"]:
        thumb = upload_file(drive, Path(payload["thumbnail_path"]), folder_id, "image/png")
        result["thumbnail_file_id"] = thumb["id"]
        result["thumbnail_preview_url"] = thumb["webViewLink"]

    emit_result(result)


if __name__ == "__main__":
    main()
