#!/usr/bin/env python3
"""
Cross-platform (Windows / Linux / macOS) Free Taiwanese Neural TTS Synthesizer.

Uses Microsoft Edge Neural TTS (`zh-TW-YunJheNeural` — natural Taiwanese Male voice,
zero GPU required, 100% free) so Windows PCs without Apple Silicon MLX can run the
exact same Audio-First episode.json pipeline!

Features:
  - Preserves silent/bumper/`channel-intro` scenes automatically
  - Preserves bilingual `"en"` caption fields 100%
  - Supports `--only S05,S05C` single-scene regeneration
  - Auto-syncs scene `durationSec`, cue `startSec/endSec`, and chapter bounds

Usage:
  .venv/Scripts/python.exe scripts/generate-tts-windows.py episodes/ep02-meta-muse-10min/episode.json
  .venv/Scripts/python.exe scripts/generate-tts-windows.py episodes/ep02-meta-muse-10min/episode.json --only S05C
"""
from __future__ import annotations

import argparse
import asyncio
import json
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

import edge_tts

for _stream in (sys.stdout, sys.stderr):
    if _stream is not None and hasattr(_stream, "reconfigure"):
        try:
            _stream.reconfigure(encoding="utf-8", errors="replace")
        except Exception:
            pass

VOICE = "zh-TW-YunJheNeural"
CUE_GAP_SEC = 0.12
SCENE_LEAD_SEC = 0.14
SCENE_TAIL_SEC = 0.30

FFMPEG = shutil.which("ffmpeg") or "ffmpeg"
FFPROBE = shutil.which("ffprobe") or "ffprobe"


def clean_spoken_text(raw: str) -> str:
    txt = raw.replace("**", "")
    txt = re.sub(r"([\u4e00-\u9fff])\([ㄅ-ㄩˊˇˋ˙]+\)", r"\1", txt)
    txt = re.sub(r"[「」『』]", "", txt)
    return txt.strip()


def ffprobe_duration(path: Path) -> float:
    out = subprocess.check_output(
        [
            FFPROBE, "-v", "error", "-show_entries", "format=duration",
            "-of", "default=noprint_wrappers=1:nokey=1", str(path),
        ],
        text=True,
    ).strip()
    return float(out)


def make_silence(out_mp3: Path, sec: float) -> None:
    subprocess.run(
        [
            FFMPEG, "-y", "-f", "lavfi", "-i", "anullsrc=r=24000:cl=mono",
            "-t", f"{sec:.3f}", "-q:a", "4", str(out_mp3),
        ],
        check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
    )


def concat_mp3(parts: list[Path], out_mp3: Path) -> None:
    with tempfile.NamedTemporaryFile("w", suffix=".txt", delete=False, encoding="utf-8") as f:
        for p in parts:
            safe = str(p.resolve()).replace("\\", "/").replace("'", "'\\''")
            f.write(f"file '{safe}'\n")
        list_path = Path(f.name)
    try:
        subprocess.run(
            [
                FFMPEG, "-y", "-f", "concat", "-safe", "0", "-i", str(list_path),
                "-ar", "24000", "-ac", "1", "-c:a", "libmp3lame", "-b:a", "128k", str(out_mp3),
            ],
            check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
        )
    finally:
        list_path.unlink(missing_ok=True)


async def synth_cue(text: str, out_mp3: Path, voice: str, rate: str) -> float:
    comm = edge_tts.Communicate(text=text, voice=voice, rate=rate)
    await comm.save(str(out_mp3))
    return ffprobe_duration(out_mp3)


async def run(episode_path: Path, voice: str, rate: str, only_set: set[str]) -> None:
    episode = json.loads(episode_path.read_text(encoding="utf-8"))
    ep_id = episode["id"]
    project_root = episode_path.parent.parent.parent
    ep_public = project_root / "public" / "episodes" / ep_id
    scene_audio_dir = ep_public / "audio"
    scene_audio_dir.mkdir(parents=True, exist_ok=True)

    with tempfile.TemporaryDirectory() as tmp_str:
        tmp = Path(tmp_str)
        lead_sil = tmp / "lead.mp3"
        gap_sil = tmp / "gap.mp3"
        tail_sil = tmp / "tail.mp3"
        make_silence(lead_sil, SCENE_LEAD_SEC)
        make_silence(gap_sil, CUE_GAP_SEC)
        make_silence(tail_sil, SCENE_TAIL_SEC)

        all_scene_mp3s: list[Path] = []
        all_global_captions: list[dict] = []
        global_cursor = 0.0
        chapter_bounds: dict[str, list[float]] = {}

        for scene in episode["scenes"]:
            sid = scene["id"]
            scene_mp3 = scene_audio_dir / f"{sid}.mp3"

            if scene.get("type") in ("micro-bumper", "cover-billboard", "channel-intro") or not scene.get("captions"):
                fixed_dur = round(float(scene.get("durationSec", 4.5)), 2)
                sil = tmp / f"{sid}_sil.mp3"
                make_silence(sil, fixed_dur)
                all_scene_mp3s.append(sil)
                ch_id = scene["chapterId"]
                if ch_id not in chapter_bounds:
                    chapter_bounds[ch_id] = [round(global_cursor, 2), round(global_cursor + fixed_dur, 2)]
                else:
                    chapter_bounds[ch_id][1] = round(global_cursor + fixed_dur, 2)
                global_cursor += fixed_dur
                print(f"[{sid}] Preserved silent/intro scene ({fixed_dur:.2f}s)")
                continue

            if only_set and sid not in only_set and scene_mp3.exists():
                dur = round(ffprobe_duration(scene_mp3), 2)
                scene["durationSec"] = dur
                scene["audioPath"] = f"episodes/{ep_id}/audio/{sid}.mp3"
                for c in scene["captions"]:
                    g = {"startSec": round(global_cursor + c["startSec"], 3), "endSec": round(global_cursor + c["endSec"], 3), "text": c["text"]}
                    if c.get("en"):
                        g["en"] = c["en"]
                    all_global_captions.append(g)
                all_scene_mp3s.append(scene_mp3)
                ch_id = scene["chapterId"]
                if ch_id not in chapter_bounds:
                    chapter_bounds[ch_id] = [round(global_cursor, 2), round(global_cursor + dur, 2)]
                else:
                    chapter_bounds[ch_id][1] = round(global_cursor + dur, 2)
                global_cursor += dur
                print(f"[{sid}] Kept existing {scene_mp3.name} ({dur:.2f}s)")
                continue

            print(f"[{sid}] Synthesizing {len(scene['captions'])} cues ({voice})...")
            parts: list[Path] = [lead_sil]
            local_cursor = SCENE_LEAD_SEC
            updated_cues = []

            for idx, cue in enumerate(scene["captions"]):
                cue_mp3 = tmp / f"{sid}_{idx:02d}.mp3"
                spoken = clean_spoken_text(cue["text"])
                dur = await synth_cue(spoken, cue_mp3, voice, rate)
                s_loc = round(local_cursor, 3)
                e_loc = round(local_cursor + dur, 3)
                new_loc = {"startSec": s_loc, "endSec": e_loc, "text": cue["text"]}
                new_glb = {"startSec": round(global_cursor + s_loc, 3), "endSec": round(global_cursor + e_loc, 3), "text": cue["text"]}
                if cue.get("en"):
                    new_loc["en"] = cue["en"]
                    new_glb["en"] = cue["en"]
                updated_cues.append(new_loc)
                all_global_captions.append(new_glb)
                parts.append(cue_mp3)
                local_cursor += dur
                if idx < len(scene["captions"]) - 1:
                    parts.append(gap_sil)
                    local_cursor += CUE_GAP_SEC

            parts.append(tail_sil)
            concat_mp3(parts, scene_mp3)
            actual_dur = round(ffprobe_duration(scene_mp3), 2)
            scene["captions"] = updated_cues
            scene["durationSec"] = actual_dur
            scene["audioPath"] = f"episodes/{ep_id}/audio/{sid}.mp3"
            all_scene_mp3s.append(scene_mp3)

            ch_id = scene["chapterId"]
            if ch_id not in chapter_bounds:
                chapter_bounds[ch_id] = [round(global_cursor, 2), round(global_cursor + actual_dur, 2)]
            else:
                chapter_bounds[ch_id][1] = round(global_cursor + actual_dur, 2)
            global_cursor += actual_dur
            print(f"    -> {scene_mp3.name} ({actual_dur:.2f}s)")

        for ch in episode.get("chapters", []):
            if ch["id"] in chapter_bounds:
                ch["startSec"], ch["endSec"] = chapter_bounds[ch["id"]]

        full_mp3 = ep_public / "voiceover.mp3"
        concat_mp3(all_scene_mp3s, full_mp3)
        episode["audioPath"] = f"episodes/{ep_id}/voiceover.mp3"
        episode_path.write_text(json.dumps(episode, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        print(f"\nDone! Windows Neural TTS voiceover: {full_mp3} ({global_cursor:.2f}s = {global_cursor/60:.2f} min)")


def main() -> None:
    parser = argparse.ArgumentParser(description="Windows/Cross-platform Neural Taiwanese TTS")
    parser.add_argument("episode_json", type=Path)
    parser.add_argument("--voice", default=VOICE)
    parser.add_argument("--rate", default="+6%")
    parser.add_argument("--only", default="", help="Comma-separated scene IDs to regenerate")
    args = parser.parse_args()
    only_set = {s.strip() for s in args.only.split(",") if s.strip()}
    asyncio.run(run(args.episode_json.resolve(), args.voice, args.rate, only_set))


if __name__ == "__main__":
    main()
