#!/usr/bin/env python3
"""
Automatic Royalty-Free Documentary B-Roll Fetcher (Pexels + Pixabay Video API).

Downloads real-world 16:9 HD stock footage and normalizes each clip via ffmpeg into
Remotion-friendly 1920x1080 30fps muted H.264 MP4 (+faststart) under `public/`.

Setup (free, ~1 min):
  1. Get a free API key from https://www.pexels.com/api/ (or https://pixabay.com/api/docs/)
  2. Put `PEXELS_API_KEY=...` (and/or `PIXABAY_API_KEY=...`) in `.env.local`

Usage:
  # Check key configuration (never prints secrets)
  node scripts/run.mjs py scripts/fetch-broll-clips.py --check

  # Fetch one clip
  node scripts/run.mjs py scripts/fetch-broll-clips.py \
    --query "tired office worker laptop night" \
    --out public/episodes/ep10-demo/broll/late-work.mp4 \
    --duration 6

  # Fetch a batch manifest for an episode
  node scripts/run.mjs py scripts/fetch-broll-clips.py \
    --manifest episodes/ep10-demo/broll-manifest.json
"""
from __future__ import annotations

import argparse
import json
import os
import shutil
import ssl
import subprocess
import sys
import tempfile
import urllib.parse
import urllib.request
from pathlib import Path
from typing import Any

try:
    import certifi
    SSL_CONTEXT: ssl.SSLContext | None = ssl.create_default_context(cafile=certifi.where())
except Exception:
    SSL_CONTEXT = None

PROJECT_ROOT = Path(__file__).resolve().parent.parent
PUBLIC_DIR = (PROJECT_ROOT / "public").resolve()
FFMPEG = shutil.which("ffmpeg") or "/opt/homebrew/bin/ffmpeg"

# Reuse shared .env.local loader without printing secret values
sys.path.insert(0, str(PROJECT_ROOT / "scripts" / "publish"))
try:
    from common import load_env_local
except Exception:
    def load_env_local() -> dict[str, str]:
        return dict(os.environ)


def ensure_safe_public_out(out_path: Path) -> Path:
    """Restrict output paths strictly inside `public/` to prevent path traversal."""
    resolved = out_path if out_path.is_absolute() else (PROJECT_ROOT / out_path)
    resolved = resolved.resolve()
    try:
        resolved.relative_to(PUBLIC_DIR)
    except ValueError as exc:
        raise ValueError(f"輸出路徑必須位於 public/ 內，拒絕寫入：{out_path}") from exc
    return resolved


def pick_best_pexels_video(
    videos: list[dict[str, Any]],
    min_duration: float = 4.0,
    orientation: str = "landscape",
    exclude_ids: set[int] | None = None,
) -> tuple[int, str, dict[str, Any]] | None:
    """Select the cleanest HD MP4 stream closest to 1920x1080 matching orientation."""
    excluded = exclude_ids or set()
    best: tuple[float, int, str, dict[str, Any]] | None = None

    for vid in videos:
        vid_id = int(vid.get("id", 0))
        if vid_id in excluded:
            continue
        dur = float(vid.get("duration") or 0)
        if dur < min_duration:
            continue

        for vf in vid.get("video_files") or []:
            if (vf.get("file_type") or "").lower() != "video/mp4":
                continue
            link = vf.get("link")
            w = int(vf.get("width") or 0)
            h = int(vf.get("height") or 0)
            if not link or w <= 0 or h <= 0:
                continue
            if orientation == "landscape" and w <= h:
                continue
            if orientation == "portrait" and h <= w:
                continue
            if min(w, h) < 720:
                continue

            # Prefer 1920x1080 (or 1080x1920) closest match; small penalty for oversized 4K bandwidth
            target_w = 1920 if orientation == "landscape" else 1080
            dist_penalty = abs(w - target_w) / 1000.0
            fps = float(vf.get("fps") or 30.0)
            fps_bonus = 0.2 if fps >= 29.0 else 0.0
            score = 10.0 - dist_penalty + fps_bonus
            if best is None or score > best[0]:
                best = (score, vid_id, link, {"width": w, "height": h, "duration": dur, "source": "pexels"})

    if best is None:
        return None
    return best[1], best[2], best[3]


def pick_best_pixabay_video(
    hits: list[dict[str, Any]],
    min_duration: float = 4.0,
    orientation: str = "landscape",
    exclude_ids: set[int] | None = None,
) -> tuple[int, str, dict[str, Any]] | None:
    """Select the cleanest Pixabay HD MP4 stream matching orientation."""
    excluded = exclude_ids or set()
    best: tuple[float, int, str, dict[str, Any]] | None = None

    for hit in hits:
        vid_id = int(hit.get("id", 0))
        if vid_id in excluded:
            continue
        dur = float(hit.get("duration") or 0)
        if dur < min_duration:
            continue
        vids = hit.get("videos") or {}
        for quality_key in ("large", "medium"):
            vf = vids.get(quality_key) or {}
            url = vf.get("url")
            w = int(vf.get("width") or 0)
            h = int(vf.get("height") or 0)
            if not url or w <= 0 or h <= 0:
                continue
            if orientation == "landscape" and w <= h:
                continue
            if orientation == "portrait" and h <= w:
                continue
            if min(w, h) < 720:
                continue
            target_w = 1920 if orientation == "landscape" else 1080
            score = 10.0 - abs(w - target_w) / 1000.0
            if best is None or score > best[0]:
                best = (score, vid_id, url, {"width": w, "height": h, "duration": dur, "source": "pixabay"})

    if best is None:
        return None
    return best[1], best[2], best[3]


def _http_get_json(url: str, headers: dict[str, str] | None = None) -> dict[str, Any]:
    req = urllib.request.Request(
        url,
        headers={
            "User-Agent": "AIVideoStudio-BrollFetcher/1.0",
            **(headers or {}),
        },
    )
    with urllib.request.urlopen(req, timeout=25, context=SSL_CONTEXT) as resp:
        return json.loads(resp.read().decode("utf-8"))


def search_broll(
    query: str,
    env: dict[str, str],
    min_duration: float = 4.0,
    orientation: str = "landscape",
    exclude_ids: set[int] | None = None,
) -> tuple[int, str, dict[str, Any]]:
    """Try Pexels first, then fall back to Pixabay."""
    pexels_key = (env.get("PEXELS_API_KEY") or "").strip()
    pixabay_key = (env.get("PIXABAY_API_KEY") or "").strip()

    if not pexels_key and not pixabay_key:
        raise RuntimeError(
            "尚未設定 `PEXELS_API_KEY`（免費申請：https://www.pexels.com/api/）或 `PIXABAY_API_KEY`！請加入 `.env.local`。"
        )

    if pexels_key:
        params = urllib.parse.urlencode({
            "query": query,
            "orientation": orientation,
            "size": "medium",
            "per_page": 12,
        })
        data = _http_get_json(
            f"https://api.pexels.com/videos/search?{params}",
            headers={"Authorization": pexels_key},
        )
        picked = pick_best_pexels_video(
            data.get("videos") or [],
            min_duration=min_duration,
            orientation=orientation,
            exclude_ids=exclude_ids,
        )
        if picked:
            return picked

    if pixabay_key:
        params = urllib.parse.urlencode({
            "key": pixabay_key,
            "q": query,
            "video_type": "film",
            "per_page": 15,
            "safesearch": "true",
        })
        data = _http_get_json(f"https://pixabay.com/api/videos/?{params}")
        picked = pick_best_pixabay_video(
            data.get("hits") or [],
            min_duration=min_duration,
            orientation=orientation,
            exclude_ids=exclude_ids,
        )
        if picked:
            return picked

    raise RuntimeError(f"找不到符合條件的實拍短片：query={query!r}, orientation={orientation}, min_duration={min_duration}")


def download_and_normalize_clip(
    url: str,
    out_path: Path,
    duration: float = 7.0,
    orientation: str = "landscape",
) -> Path:
    """Download MP4 and transcode into Remotion-safe muted 30fps H.264 (+faststart)."""
    safe_out = ensure_safe_public_out(out_path)
    safe_out.parent.mkdir(parents=True, exist_ok=True)
    target_w, target_h = (1920, 1080) if orientation == "landscape" else (1080, 1920)

    with tempfile.TemporaryDirectory(prefix="broll-fetch-") as tmpdir:
        raw_mp4 = Path(tmpdir) / "raw.mp4"
        req = urllib.request.Request(url, headers={"User-Agent": "AIVideoStudio-BrollFetcher/1.0"})
        with urllib.request.urlopen(req, timeout=60, context=SSL_CONTEXT) as resp, open(raw_mp4, "wb") as fh:
            shutil.copyfileobj(resp, fh)

        vf = f"scale={target_w}:{target_h}:force_original_aspect_ratio=increase,crop={target_w}:{target_h},fps=30"
        cmd = [
            FFMPEG,
            "-y",
            "-i",
            str(raw_mp4),
            "-t",
            f"{duration:.2f}",
            "-vf",
            vf,
            "-an",
            "-c:v",
            "libx264",
            "-preset",
            "fast",
            "-crf",
            "22",
            "-pix_fmt",
            "yuv420p",
            "-movflags",
            "+faststart",
            str(safe_out),
        ]
        subprocess.run(cmd, check=True, capture_output=True)

    return safe_out


def load_manifest_jobs(manifest_path: Path) -> list[dict[str, Any]]:
    data = json.loads(manifest_path.read_text(encoding="utf-8"))
    ep_dir = str(data.get("episode_dir") or "").strip().strip("/")
    jobs: list[dict[str, Any]] = []
    for item in data.get("clips") or []:
        fname = str(item["filename"]).strip()
        if "/" in fname or "\\" in fname or ".." in fname:
            raise ValueError(f"manifest filename 不可含路徑字元：{fname}")
        out_rel = Path("public") / ep_dir / fname if ep_dir else Path("public") / fname
        jobs.append({
            "query": str(item["query"]).strip(),
            "out": out_rel,
            "duration": float(item.get("duration", 7.0)),
            "orientation": str(item.get("orientation", "landscape")),
        })
    return jobs


def main() -> None:
    parser = argparse.ArgumentParser(description="Fetch & normalize royalty-free documentary B-roll MP4s")
    parser.add_argument("--check", action="store_true", help="Check whether Pexels/Pixabay keys are configured")
    parser.add_argument("--query", help="English search query for a single B-roll clip")
    parser.add_argument("--out", type=Path, help="Output MP4 path under public/")
    parser.add_argument("--duration", type=float, default=7.0, help="Trimmed clip duration in seconds (default: 7.0)")
    parser.add_argument("--orientation", choices=["landscape", "portrait"], default="landscape")
    parser.add_argument("--manifest", type=Path, help="Batch JSON manifest path")
    parser.add_argument("--dry-run", action="store_true", help="Validate manifest/paths without calling network")
    args = parser.parse_args()

    env = load_env_local()
    if args.check:
        has_pexels = bool((env.get("PEXELS_API_KEY") or "").strip())
        has_pixabay = bool((env.get("PIXABAY_API_KEY") or "").strip())
        print(json.dumps({
            "pexels_configured": has_pexels,
            "pixabay_configured": has_pixabay,
            "ready": has_pexels or has_pixabay,
            "ffmpeg": FFMPEG,
        }, ensure_ascii=False, indent=2))
        sys.exit(0 if (has_pexels or has_pixabay) else 1)

    if args.manifest:
        jobs = load_manifest_jobs(args.manifest)
    elif args.query and args.out:
        jobs = [{
            "query": args.query,
            "out": args.out,
            "duration": args.duration,
            "orientation": args.orientation,
        }]
    else:
        parser.error("請提供 `--check`、`--manifest <file>`，或同時提供 `--query` 與 `--out`。")

    used_ids: set[int] = set()
    results = []
    for job in jobs:
        safe_out = ensure_safe_public_out(Path(job["out"]))
        if args.dry_run:
            results.append({"query": job["query"], "out": str(safe_out.relative_to(PROJECT_ROOT)), "status": "dry_run"})
            continue
        vid_id, url, meta = search_broll(
            query=job["query"],
            env=env,
            min_duration=min(4.0, job["duration"]),
            orientation=job["orientation"],
            exclude_ids=used_ids,
        )
        used_ids.add(vid_id)
        written = download_and_normalize_clip(
            url=url,
            out_path=safe_out,
            duration=job["duration"],
            orientation=job["orientation"],
        )
        results.append({
            "query": job["query"],
            "out": str(written.relative_to(PROJECT_ROOT)),
            "video_id": vid_id,
            **meta,
        })

    print(json.dumps({"fetched": len(results), "clips": results}, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
