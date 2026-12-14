#!/usr/bin/env python3
"""
Generate concise, punchy Taiwanese Male voiceover locally on Apple Silicon
using `mlx-audio` + `Qwen3-TTS-12Hz-1.7B-VoiceDesign-8bit` (Metal GPU).

Supports both:
  --mode voice_design (default): Designs a clean Taiwanese Mandarin male voice
                                 (no Beijing/Mainland retroflex accent) with fixed seed
  --mode custom_voice:           Uses preset CustomVoice speakers

Usage:
  .venv-mlx/bin/python scripts/generate-qwen-tts.py episodes/ep01-php2shell/episode.json
"""
from __future__ import annotations

import argparse
import inspect
import json
import os
import re
import shutil
import subprocess
import tempfile
from pathlib import Path

import mlx.core as mx
import numpy as np
import soundfile as sf
from mlx_audio.tts.utils import load_model

try:
    import zhconv
except ImportError:
    zhconv = None

DEFAULT_VD_MODEL = os.environ.get(
    "QWEN_VD_MODEL", "mlx-community/Qwen3-TTS-12Hz-1.7B-VoiceDesign-8bit"
)
DEFAULT_CV_MODEL = os.environ.get(
    "QWEN_CV_MODEL", "mlx-community/Qwen3-TTS-12Hz-1.7B-CustomVoice-8bit"
)
DEFAULT_BASE_MODEL = os.environ.get(
    "QWEN_BASE_MODEL", "mlx-community/Qwen3-TTS-12Hz-1.7B-Base-8bit"
)
DEFAULT_INSTRUCT = os.environ.get(
    "QWEN_TTS_INSTRUCT",
    "三十歲左右的台灣男生，道地台灣國語口音，發音輕柔自然、完全沒有大陸腔與捲舌兒化音；講話簡潔有力、乾脆俐落、節奏明快、咬字清楚，像台灣科技頻道主持人直接講重點。",
)

FFMPEG = shutil.which("ffmpeg") or "/opt/homebrew/bin/ffmpeg"
FFPROBE = shutil.which("ffprobe") or "/opt/homebrew/bin/ffprobe"

CUE_GAP_SEC = 0.10
SCENE_LEAD_SEC = 0.14
SCENE_TAIL_SEC = 0.32


TAIWAN_TTS_FIXES = {
    "php -v": "php 減 v",
    "php.ini": "php 點 ini",
    "libphp.so": "lib php 點 s o",
    "ASLR": "A S L R",
    "WAF": "W A F",
    "zval": "z val",
    "鑰匙": "钥匙",
    "變成": "变成",
    "PChome": "P C home",
    "Gmail": "G mail",
    "iOS": "I O S",
    "IG": "I G",
    "VPN": "V P N",
    "AI Agent": "A I Agent",
    "Data Controls": "Data Controls",
    "Always ask": "Always ask",
    "Activity Log": "Activity Log",
    "Sentinel": "Sentinel",
    "Connectors": "Connectors",
    "Routines": "Routines",
    "Spaces": "Spaces",
    "Soul": "Soul",
    "App Store": "App Store",
    "Google Play": "Google Play",
    "Google Maps": "Google Maps",
    "LINE": "LINE",
    "Reels": "Reels",
    "muse.ai": "muse 點 a i",
}


def clean_for_qwen(text: str) -> str:
    out = re.sub(r"\*\*", "", text)
    out = re.sub(r"([\u4e00-\u9fff])\([ㄅ-ㄩˊˇˋ˙]+\)", r"\1", out)
    for src, dst in TAIWAN_TTS_FIXES.items():
        out = out.replace(src, dst)
    # Qwen3-TTS is trained primarily on Simplified Chinese glyphs; converting
    # Traditional -> Simplified (glyph-only zh-hans, preserving Taiwan wording)
    # prevents misreads like 餐廳->餐天, 廚房->喬房, 鍋鏟->窩仙, 員工->雲公,
    # 編號->電號, 確認->插卡切 while keeping on-screen subtitles Traditional.
    if zhconv is not None:
        out = zhconv.convert(out, "zh-hans")
    return out.strip()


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


def make_silence(path: Path, seconds: float) -> None:
    cmd = [
        FFMPEG,
        "-y",
        "-f",
        "lavfi",
        "-i",
        "anullsrc=r=24000:cl=mono",
        "-t",
        f"{seconds:.3f}",
        "-c:a",
        "libmp3lame",
        "-b:a",
        "160k",
        str(path),
    ]
    subprocess.run(cmd, capture_output=True, check=True)


def concat_mp3(inputs: list[Path], output: Path) -> None:
    output.parent.mkdir(parents=True, exist_ok=True)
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
            "24000",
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


def trim_and_save_mp3(
    audio_arr: np.ndarray, sample_rate: int, out_mp3: Path, tempo: float = 1.08
) -> float:
    wav_path = out_mp3.with_suffix(".wav")
    arr = np.asarray(audio_arr, dtype=np.float32).squeeze()
    sf.write(str(wav_path), arr, samplerate=sample_rate, subtype="PCM_16")
    af = (
        f"silenceremove=start_periods=1:start_threshold=-46dB:start_silence=0.04,"
        f"areverse,silenceremove=start_periods=1:start_threshold=-46dB:start_silence=0.06,areverse,"
        f"atempo={tempo:.2f},loudnorm=I=-16:TP=-1.5:LRA=11"
    )
    cmd = [
        FFMPEG,
        "-y",
        "-i",
        str(wav_path),
        "-af",
        af,
        "-ar",
        "24000",
        "-ac",
        "1",
        "-c:a",
        "libmp3lame",
        "-b:a",
        "160k",
        str(out_mp3),
    ]
    subprocess.run(cmd, capture_output=True, check=True)
    wav_path.unlink(missing_ok=True)
    return ffprobe_duration(out_mp3)


def prepare_ref_wav(ref_audio: Path, tmp_dir: Path) -> Path:
    out_wav = tmp_dir / "ref_anchor_24k.wav"
    subprocess.run(
        [
            FFMPEG,
            "-y",
            "-i",
            str(ref_audio),
            "-ar",
            "24000",
            "-ac",
            "1",
            "-c:a",
            "pcm_s16le",
            str(out_wav),
        ],
        capture_output=True,
        check=True,
    )
    return out_wav


def generate_cue_audio(
    model,
    text: str,
    mode: str,
    speaker: str,
    instruct: str,
    seed: int,
    ref_audio_path: str | None = None,
    ref_text: str | None = None,
) -> tuple[np.ndarray, int]:
    mx.random.seed(seed)
    max_toks = min(420, max(120, int(len(text) * 6.5)))
    if mode == "voice_clone":
        if not ref_audio_path:
            raise ValueError("--ref-audio is required for --mode voice_clone")
        fn = getattr(model, "generate")
        sig = inspect.signature(fn)
        kwargs: dict = {
            "text": text,
            "ref_audio": ref_audio_path,
        }
        if ref_text and "ref_text" in sig.parameters:
            kwargs["ref_text"] = (
                zhconv.convert(ref_text, "zh-hans") if zhconv is not None else ref_text
            )
        if "lang_code" in sig.parameters:
            kwargs["lang_code"] = "chinese"
        elif "language" in sig.parameters:
            kwargs["language"] = "Chinese"
        if "temperature" in sig.parameters:
            kwargs["temperature"] = 0.75
        if "repetition_penalty" in sig.parameters:
            kwargs["repetition_penalty"] = 1.08
        if "max_tokens" in sig.parameters:
            kwargs["max_tokens"] = max_toks
    elif mode == "voice_design":
        fn = getattr(model, "generate_voice_design", None) or getattr(model, "generate")
        sig = inspect.signature(fn)
        kwargs = {"text": text}
        if "instruct" in sig.parameters:
            kwargs["instruct"] = instruct
        if "language" in sig.parameters:
            kwargs["language"] = "Chinese"
        elif "lang_code" in sig.parameters:
            kwargs["lang_code"] = "zh"
        if "temperature" in sig.parameters:
            kwargs["temperature"] = 0.85
        if "repetition_penalty" in sig.parameters:
            kwargs["repetition_penalty"] = 1.08
        if "max_tokens" in sig.parameters:
            kwargs["max_tokens"] = max_toks
    else:
        fn = getattr(model, "generate_custom_voice", None) or getattr(model, "generate")
        sig = inspect.signature(fn)
        kwargs = {"text": text}
        if "speaker" in sig.parameters:
            kwargs["speaker"] = speaker
        if "language" in sig.parameters:
            kwargs["language"] = "Chinese"
        if "instruct" in sig.parameters and instruct:
            kwargs["instruct"] = instruct
        if "max_tokens" in sig.parameters:
            kwargs["max_tokens"] = max_toks

    results = list(fn(**kwargs))
    if not results:
        raise RuntimeError(f"Qwen3-TTS returned empty results for text: {text}")
    chunks = [np.asarray(r.audio, dtype=np.float32).squeeze() for r in results]
    audio = np.concatenate(chunks) if len(chunks) > 1 else chunks[0]
    sr = getattr(results[0], "sample_rate", None) or getattr(model, "sample_rate", 24000)
    return audio, int(sr)


def main() -> None:
    parser = argparse.ArgumentParser(description="Generate concise Taiwanese male voiceover via Qwen3-TTS MLX")
    parser.add_argument("episode_json")
    parser.add_argument(
        "--mode",
        choices=["voice_clone", "voice_design", "custom_voice"],
        default="voice_clone",
    )
    parser.add_argument("--model", default="")
    parser.add_argument("--speaker", default="dylan")
    parser.add_argument("--instruct", default=DEFAULT_INSTRUCT)
    parser.add_argument("--ref-audio", default="", help="Path to 5-10s Taiwanese male anchor reference audio")
    parser.add_argument("--ref-text", default="", help="Exact transcript of the reference audio clip")
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--tempo", type=float, default=1.06)
    parser.add_argument("--only", default="", help="Comma-separated scene IDs to regenerate (e.g. S05,S07)")
    args = parser.parse_args()

    only_set = {s.strip() for s in args.only.split(",") if s.strip()} if args.only else set()

    default_map = {
        "voice_clone": DEFAULT_BASE_MODEL,
        "voice_design": DEFAULT_VD_MODEL,
        "custom_voice": DEFAULT_CV_MODEL,
    }
    model_id = args.model or default_map[args.mode]
    ep_path = Path(args.episode_json).resolve()
    project_root = Path(__file__).resolve().parent.parent
    episode = json.loads(ep_path.read_text(encoding="utf-8"))
    ep_id = episode["id"]
    public_ep_dir = project_root / "public" / "episodes" / ep_id
    scene_audio_dir = public_ep_dir / "audio"
    scene_audio_dir.mkdir(parents=True, exist_ok=True)

    print(f"Loading MLX model ({args.mode}): {model_id} ...")
    model = load_model(model_id)

    with tempfile.TemporaryDirectory() as tmp_str:
        tmp = Path(tmp_str)
        ref_wav_str: str | None = None
        if args.mode == "voice_clone":
            if not args.ref_audio:
                raise SystemExit("Error: --ref-audio is required in voice_clone mode.")
            ref_wav = prepare_ref_wav(Path(args.ref_audio).resolve(), tmp)
            ref_wav_str = str(ref_wav)
            print(f"Locked reference anchor audio: {ref_wav_str}")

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
            sid_tag = scene["id"]
            scene_mp3 = scene_audio_dir / f"{sid_tag}.mp3"

            # Skip silent / visual-only scenes (e.g., micro-bumper, channel-intro) while preserving timeline
            if scene.get("type") in ("micro-bumper", "cover-billboard", "channel-intro") or not scene.get("captions"):
                fixed_dur = round(float(scene.get("durationSec", 1.5)), 2)
                bumper_sil = tmp / f"{sid_tag}_sil.mp3"
                make_silence(bumper_sil, fixed_dur)
                all_scene_mp3s.append(bumper_sil)
                ch_id = scene["chapterId"]
                if ch_id not in chapter_bounds:
                    chapter_bounds[ch_id] = [round(global_cursor, 2), round(global_cursor + fixed_dur, 2)]
                else:
                    chapter_bounds[ch_id][1] = round(global_cursor + fixed_dur, 2)
                global_cursor += fixed_dur
                print(f"[{sid_tag}] Preserved silent/bumper scene ({fixed_dur:.2f}s)")
                continue

            if only_set and sid_tag not in only_set and scene_mp3.exists():
                actual_scene_dur = round(ffprobe_duration(scene_mp3), 2)
                scene["durationSec"] = actual_scene_dur
                scene["audioPath"] = f"episodes/{ep_id}/audio/{sid_tag}.mp3"
                for c in scene["captions"]:
                    g_cue = {
                        "startSec": round(global_cursor + c["startSec"], 3),
                        "endSec": round(global_cursor + c["endSec"], 3),
                        "text": c["text"],
                    }
                    if c.get("en"):
                        g_cue["en"] = c["en"]
                    all_global_captions.append(g_cue)
                all_scene_mp3s.append(scene_mp3)
                ch_id = scene["chapterId"]
                if ch_id not in chapter_bounds:
                    chapter_bounds[ch_id] = [round(global_cursor, 2), round(global_cursor + actual_scene_dur, 2)]
                else:
                    chapter_bounds[ch_id][1] = round(global_cursor + actual_scene_dur, 2)
                global_cursor += actual_scene_dur
                print(f"[{sid_tag}] Kept existing {scene_mp3.name} ({actual_scene_dur:.2f}s)")
                continue

            print(f"[{sid_tag}] Generating {len(scene['captions'])} cues ({args.mode})...")
            parts: list[Path] = [lead_sil]
            local_cursor = SCENE_LEAD_SEC
            updated_captions = []

            for idx, cue in enumerate(scene["captions"]):
                cue_mp3 = tmp / f"{sid_tag}_{idx:02d}.mp3"
                spoken = clean_for_qwen(cue["text"])
                max_expected = max(8.0, len(spoken) * 0.42)
                dur = 0.0
                for attempt in range(4):
                    audio_arr, sr = generate_cue_audio(
                        model,
                        spoken,
                        args.mode,
                        args.speaker,
                        args.instruct,
                        args.seed + attempt * 11,
                        ref_audio_path=ref_wav_str,
                        ref_text=args.ref_text or None,
                    )
                    dur = trim_and_save_mp3(audio_arr, sr, cue_mp3, tempo=args.tempo)
                    if dur <= max_expected:
                        break
                    print(f"    [retry {attempt+1}] {sid_tag}_{idx:02d} dur={dur:.1f}s > {max_expected:.1f}s")

                start_local = round(local_cursor, 3)
                end_local = round(local_cursor + dur, 3)
                new_local = {"startSec": start_local, "endSec": end_local, "text": cue["text"]}
                new_global = {
                    "startSec": round(global_cursor + start_local, 3),
                    "endSec": round(global_cursor + end_local, 3),
                    "text": cue["text"],
                }
                if cue.get("en"):
                    new_local["en"] = cue["en"]
                    new_global["en"] = cue["en"]
                updated_captions.append(new_local)
                all_global_captions.append(new_global)
                parts.append(cue_mp3)
                local_cursor += dur
                if idx < len(scene["captions"]) - 1:
                    parts.append(gap_sil)
                    local_cursor += CUE_GAP_SEC

            parts.append(tail_sil)
            scene_mp3 = scene_audio_dir / f"{sid_tag}.mp3"
            concat_mp3(parts, scene_mp3)
            actual_scene_dur = round(ffprobe_duration(scene_mp3), 2)

            scene["captions"] = updated_captions
            scene["durationSec"] = actual_scene_dur
            scene["audioPath"] = f"episodes/{ep_id}/audio/{sid_tag}.mp3"
            if scene.get("type") == "mapping-board" and updated_captions:
                scene["data"]["pivotDurationSec"] = round(updated_captions[0]["endSec"] + 0.12, 2)
            all_scene_mp3s.append(scene_mp3)

            ch_id = scene["chapterId"]
            if ch_id not in chapter_bounds:
                chapter_bounds[ch_id] = [round(global_cursor, 2), round(global_cursor + actual_scene_dur, 2)]
            else:
                chapter_bounds[ch_id][1] = round(global_cursor + actual_scene_dur, 2)

            global_cursor += actual_scene_dur
            print(f"    -> {scene_mp3.name} ({actual_scene_dur:.2f}s)")

        full_mp3 = public_ep_dir / "voiceover.mp3"
        concat_mp3(all_scene_mp3s, full_mp3)
        full_dur = round(ffprobe_duration(full_mp3), 2)

        captions_file = public_ep_dir / "captions.json"
        captions_file.write_text(
            json.dumps(all_global_captions, ensure_ascii=False, indent=2),
            encoding="utf-8",
        )
        for ch in episode["chapters"]:
            if ch["id"] in chapter_bounds:
                ch["startSec"], ch["endSec"] = chapter_bounds[ch["id"]]

        episode["audioPath"] = f"episodes/{ep_id}/voiceover.mp3"
        episode["captionsPath"] = None
        ep_path.write_text(json.dumps(episode, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

        print(f"\nDone! Taiwanese Male voiceover: {full_mp3} ({full_dur:.2f}s = {full_dur/60:.2f} min)")


if __name__ == "__main__":
    main()
