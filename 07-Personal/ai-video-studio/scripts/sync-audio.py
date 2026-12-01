#!/usr/bin/env python3
"""
Sync externally generated per-scene audio files (e.g. from ComfyUI UI: S01.wav ~ S10.wav / .flac / .mp3)
into Remotion's `episode.json` automatically:
  1. Finds S01.* ~ S10.* in `public/episodes/<id>/audio/` (prefers newest .wav/.flac/.m4a/.mp3)
  2. Converts non-MP3 files to normalized 128k MP3 (`S01.mp3` ~ `S10.mp3`)
  3. Measures exact audio duration via ffprobe and updates `durationSec`, `audioPath`,
     character-weighted caption timestamps, and chapter bounds in `episode.json`
  4. Concatenates all scenes into `public/episodes/<id>/voiceover.mp3`

Usage:
  .venv/bin/python scripts/sync-audio.py episodes/ep01-php2shell/episode.json
"""
from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

FFMPEG = shutil.which("ffmpeg") or "/opt/homebrew/bin/ffmpeg"
FFPROBE = shutil.which("ffprobe") or "/opt/homebrew/bin/ffprobe"
AUDIO_EXTS = [".wav", ".flac", ".m4a", ".ogg", ".mp3"]


def ffprobe_duration(path: Path) -> float:
    cmd = [
        FFPROBE,
        "-v",
        "error",
        "-show_entries",
        "format=duration",
        "-of",
        "default=noprint_wrappers=1:nokey=1",
        str(path),
    ]
    res = subprocess.run(cmd, capture_output=True, text=True, check=True)
    return float(res.stdout.strip())


def pick_source_audio(audio_dir: Path, scene_id: str) -> Path | None:
    candidates: list[Path] = []
    for ext in AUDIO_EXTS:
        p = audio_dir / f"{scene_id}{ext}"
        if p.exists():
            candidates.append(p)
    if not candidates:
        return None
    # Prefer the most recently modified file so newly exported ComfyUI .wav/.flac overrides old .mp3
    candidates.sort(key=lambda p: p.stat().st_mtime, reverse=True)
    return candidates[0]


def convert_to_mp3(src: Path, dst: Path) -> None:
    if src.resolve() == dst.resolve():
        return
    cmd = [
        FFMPEG,
        "-y",
        "-i",
        str(src),
        "-ar",
        "44100",
        "-ac",
        "1",
        "-c:a",
        "libmp3lame",
        "-b:a",
        "160k",
        str(dst),
    ]
    subprocess.run(cmd, capture_output=True, check=True)


def concat_mp3(inputs: list[Path], output: Path) -> None:
    with tempfile.NamedTemporaryFile("w", suffix=".txt", delete=False) as tf:
        for p in inputs:
            tf.write(f"file '{p.resolve()}'\n")
        list_path = tf.name
    try:
        cmd = [
            FFMPEG,
            "-y",
            "-f",
            "concat",
            "-safe",
            "0",
            "-i",
            list_path,
            "-ar",
            "44100",
            "-ac",
            "1",
            "-c:a",
            "libmp3lame",
            "-b:a",
            "160k",
            str(output),
        ]
        subprocess.run(cmd, capture_output=True, check=True)
    finally:
        os.unlink(list_path)


def sync_episode_audio(episode_json_path: Path) -> None:
    project_root = Path(__file__).resolve().parent.parent
    episode = json.loads(episode_json_path.read_text(encoding="utf-8"))
    ep_id = episode["id"]
    public_ep_dir = project_root / "public" / "episodes" / ep_id
    audio_dir = public_ep_dir / "audio"
    audio_dir.mkdir(parents=True, exist_ok=True)

    all_scene_mp3s: list[Path] = []
    all_global_captions: list[dict] = []
    global_cursor = 0.0
    chapter_bounds: dict[str, list[float]] = {}

    for scene in episode["scenes"]:
        sid = scene["id"]
        src = pick_source_audio(audio_dir, sid)
        if not src:
            print(f"[SKIP] {sid}: no audio found in {audio_dir}")
            continue

        dst_mp3 = audio_dir / f"{sid}.mp3"
        if src.suffix.lower() != ".mp3":
            print(f"[{sid}] Converting {src.name} -> {dst_mp3.name}")
            convert_to_mp3(src, dst_mp3)

        dur = round(ffprobe_duration(dst_mp3), 2)
        scene["durationSec"] = dur
        scene["audioPath"] = f"episodes/{ep_id}/audio/{sid}.mp3"
        all_scene_mp3s.append(dst_mp3)

        # Proportionally distribute caption cues across actual spoken duration
        captions = scene.get("captions", [])
        if captions:
            weights = [max(1, len(c["text"])) for c in captions]
            total_w = sum(weights)
            lead = 0.15
            usable = max(0.5, dur - 0.35)
            local_t = lead
            new_caps = []
            for c, w in zip(captions, weights):
                span = usable * (w / total_w)
                start_s = round(local_t, 3)
                end_s = round(min(dur, local_t + span), 3)
                new_caps.append({"startSec": start_s, "endSec": end_s, "text": c["text"]})
                all_global_captions.append(
                    {
                        "startSec": round(global_cursor + start_s, 3),
                        "endSec": round(global_cursor + end_s, 3),
                        "text": c["text"],
                    }
                )
                local_t += span
            scene["captions"] = new_caps
            if scene.get("type") == "mapping-board" and new_caps:
                scene["data"]["pivotDurationSec"] = round(new_caps[0]["endSec"] + 0.15, 2)

        ch_id = scene["chapterId"]
        if ch_id not in chapter_bounds:
            chapter_bounds[ch_id] = [round(global_cursor, 2), round(global_cursor + dur, 2)]
        else:
            chapter_bounds[ch_id][1] = round(global_cursor + dur, 2)

        global_cursor += dur
        print(f"[{sid}] Synced {src.name} -> {dur:.2f}s")

    if all_scene_mp3s:
        full_mp3 = public_ep_dir / "voiceover.mp3"
        concat_mp3(all_scene_mp3s, full_mp3)
        episode["audioPath"] = f"episodes/{ep_id}/voiceover.mp3"

    for ch in episode["chapters"]:
        if ch["id"] in chapter_bounds:
            ch["startSec"], ch["endSec"] = chapter_bounds[ch["id"]]

    (public_ep_dir / "captions.json").write_text(
        json.dumps(all_global_captions, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
    episode_json_path.write_text(
        json.dumps(episode, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    print(f"\nSynced {len(all_scene_mp3s)} scenes (total {global_cursor:.2f}s = {global_cursor/60:.2f} min)!")


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: sync-audio.py <path-to-episode.json>")
        sys.exit(1)
    sync_episode_audio(Path(sys.argv[1]).resolve())
