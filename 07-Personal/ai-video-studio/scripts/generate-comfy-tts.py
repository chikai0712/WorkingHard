#!/usr/bin/env python3
"""
Generate human-grade natural Chinese male voiceover via local ComfyUI API
(http://127.0.0.1:8188) using FishAudioTextToSpeech or BreezeTextToSpeech,
save per-scene MP3s into `public/episodes/<id>/audio/S01.mp3..S12.mp3`,
and automatically sync durations & subtitles back into `episode.json`.

Usage:
  .venv/bin/python scripts/generate-comfy-tts.py episodes/ep01-php2shell/episode.json --provider fish --test
  .venv/bin/python scripts/generate-comfy-tts.py episodes/ep01-php2shell/episode.json --provider fish
  .venv/bin/python scripts/generate-comfy-tts.py episodes/ep01-php2shell/episode.json --provider breeze
"""
from __future__ import annotations

import argparse
import json
import os
import re
import subprocess
import sys
import time
import urllib.parse
import urllib.request
from pathlib import Path

COMFY_URL = os.environ.get("COMFY_URL", "http://127.0.0.1:8188")

ZHUYIN_TO_READABLE = {
    "ㄏㄤˊ": "行",
    "ㄔㄨㄥˊ": "重",
    "ㄓㄨㄥˋ": "中",
    "ㄙㄞ": "塞",
    "ㄘㄤˊ": "藏",
}


def clean_text_for_partner_tts(captions: list[dict]) -> str:
    lines = []
    for c in captions:
        t = c["text"]
        t = re.sub(r"\*\*", "", t)
        # Strip inline Zhuyin markers `(ㄏㄤˊ)` -> keep natural Chinese char; Fish/Breeze handles context natively
        t = re.sub(r"([\u4e00-\u9fff])\([ㄅ-ㄩˊˇˋ˙]+\)", r"\1", t)
        lines.append(t.strip())
    return " ".join(lines)


def build_fish_workflow(text: str, prefix: str, voice_name: str = "News Narrator (zh)") -> dict:
    return {
        "1": {
            "class_type": "FishAudioVoiceSelector",
            "inputs": {
                "voice": voice_name,
            },
        },
        "2": {
            "class_type": "FishAudioTextToSpeech",
            "inputs": {
                "text": text,
                "model": "s2.1-pro",
                "model.voices.voice0": ["1", 0],
                "model.temperature": 0.65,
                "model.top_p": 0.7,
                "model.speed": 1.05,
                "model.volume": 0.0,
                "model.normalize": True,
                "seed": 42,
            },
        },
        "3": {
            "class_type": "SaveAudioMP3",
            "inputs": {
                "audio": ["2", 0],
                "filename_prefix": prefix,
                "quality": "V0",
            },
        },
    }


def build_breeze_workflow(text: str, prefix: str, voice_name: str = "晨曦讲解员") -> dict:
    return {
        "1": {
            "class_type": "BreezeVoiceSelector",
            "inputs": {
                "language": "Chinese",
                "language.voice": voice_name,
            },
        },
        "2": {
            "class_type": "BreezeTextToSpeech",
            "inputs": {
                "voice": ["1", 0],
                "text": text,
                "language": "Chinese",
                "language.model": "Breeze TTS 2",
            },
        },
        "3": {
            "class_type": "SaveAudioMP3",
            "inputs": {
                "audio": ["2", 0],
                "filename_prefix": prefix,
                "quality": "V0",
            },
        },
    }


def comfy_post(path: str, payload: dict) -> dict:
    data = json.dumps(payload).encode("utf-8")
    req = urllib.request.Request(
        f"{COMFY_URL}{path}",
        data=data,
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=30) as resp:
            return json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as e:
        body = e.read().decode("utf-8", errors="replace")
        raise RuntimeError(f"ComfyUI HTTP {e.code}: {body}") from e


def comfy_get(path: str) -> dict:
    with urllib.request.urlopen(f"{COMFY_URL}{path}", timeout=30) as resp:
        return json.loads(resp.read().decode("utf-8"))


def comfy_download(filename: str, subfolder: str, file_type: str, dest: Path) -> None:
    qs = urllib.parse.urlencode({"filename": filename, "subfolder": subfolder, "type": file_type})
    with urllib.request.urlopen(f"{COMFY_URL}/view?{qs}", timeout=60) as resp:
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_bytes(resp.read())


def wait_for_audio(prompt_id: str, timeout_sec: int = 180) -> dict:
    start = time.time()
    while time.time() - start < timeout_sec:
        hist = comfy_get(f"/history/{prompt_id}")
        if prompt_id in hist:
            entry = hist[prompt_id]
            status = entry.get("status", {})
            if status.get("status_str") == "error":
                raise RuntimeError(f"ComfyUI execution error: {json.dumps(status, ensure_ascii=False)}")
            outputs = entry.get("outputs", {})
            for node_out in outputs.values():
                audio_list = node_out.get("audio") or node_out.get("audios")
                if audio_list:
                    return audio_list[0]
            if status.get("completed"):
                raise RuntimeError(f"ComfyUI completed without audio output: {json.dumps(entry, ensure_ascii=False)}")
        time.sleep(1.5)
    raise TimeoutError(f"ComfyUI prompt {prompt_id} timed out after {timeout_sec}s")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("episode_json")
    parser.add_argument("--provider", choices=["fish", "breeze"], default="fish")
    parser.add_argument("--voice", default="")
    parser.add_argument("--test", action="store_true", help="Only run S01 to verify auth/schema")
    args = parser.parse_args()

    ep_path = Path(args.episode_json).resolve()
    project_root = Path(__file__).resolve().parent.parent
    episode = json.loads(ep_path.read_text(encoding="utf-8"))
    ep_id = episode["id"]
    audio_dir = project_root / "public" / "episodes" / ep_id / "audio"
    audio_dir.mkdir(parents=True, exist_ok=True)

    scenes = episode["scenes"][:1] if args.test else episode["scenes"]
    for scene in scenes:
        sid = scene["id"]
        text = clean_text_for_partner_tts(scene["captions"])
        prefix = f"ai-video-studio/{ep_id}/{sid}"
        if args.provider == "fish":
            wf = build_fish_workflow(text, prefix, args.voice or "News Narrator (zh)")
        else:
            wf = build_breeze_workflow(text, prefix, args.voice or "晨曦讲解员")

        print(f"[{sid}] Submitting to ComfyUI ({args.provider})...")
        payload: dict = {"prompt": wf}
        api_key = os.environ.get("COMFY_API_KEY", "").strip()
        if api_key:
            payload["extra_data"] = {"api_key_comfy_org": api_key}
        res = comfy_post("/prompt", payload)
        prompt_id = res["prompt_id"]
        info = wait_for_audio(prompt_id)
        out_mp3 = audio_dir / f"{sid}.mp3"
        comfy_download(info["filename"], info.get("subfolder", ""), info.get("type", "output"), out_mp3)
        print(f"    -> Downloaded {out_mp3.name} ({out_mp3.stat().st_size // 1024} KB)")

    if not args.test:
        sync_script = project_root / "scripts" / "sync-audio.py"
        subprocess.run([sys.executable, str(sync_script), str(ep_path)], check=True)


if __name__ == "__main__":
    main()
