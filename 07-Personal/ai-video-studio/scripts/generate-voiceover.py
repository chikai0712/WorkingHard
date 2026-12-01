#!/usr/bin/env python3
"""
Generate natural Male Neural Chinese TTS voiceover for any episode.json
using local offline `sherpa-onnx` + `kokoro-int8-multi-lang-v1_0` (`sid=50` zm_yunxi,
a lively, warm, conversational male Mandarin voice — 100% free & offline on Apple Silicon!).

Also supports `--engine macos` and `--engine edge`.

Usage:
  .venv/bin/python scripts/generate-voiceover.py episodes/ep01-php2shell/episode.json
  .venv/bin/python scripts/generate-voiceover.py episodes/ep01-php2shell/episode.json --engine kokoro --sid 50 --speed 1.08
"""
from __future__ import annotations

import argparse
import asyncio
import json
import os
import re
import shutil
import subprocess
import tempfile
from pathlib import Path

import soundfile as sf
import zhconv

VOICE = os.environ.get("TTS_VOICE", "zh-TW-YunJheNeural")
MACOS_VOICE = os.environ.get("MACOS_VOICE", "Meijia")
MACOS_RATE = os.environ.get("MACOS_RATE", "205")
RATE = os.environ.get("TTS_RATE", "+5%")
CUE_GAP_SEC = 0.16
SCENE_LEAD_SEC = 0.20
SCENE_TAIL_SEC = 0.45

FFMPEG = shutil.which("ffmpeg") or "/opt/homebrew/bin/ffmpeg"
FFPROBE = shutil.which("ffprobe") or "/opt/homebrew/bin/ffprobe"
SAY = shutil.which("say") or "/usr/bin/say"

# Unambiguous single-pronunciation Simplified Chinese homophones for Zhuyin annotations `字(注音)`
ZHUYIN_TO_HOMOPHONE = {
    "ㄏㄤˊ": "航",
    "ㄒㄧㄥˊ": "形",
    "ㄔㄨㄥˊ": "虫",
    "ㄓㄨㄥˋ": "仲",
    "ㄙㄞ": "腮",
    "ㄘㄤˊ": "仓",
    "ㄓㄤˇ": "掌",
    "ㄔㄤˊ": "常",
    "ㄐㄧㄚˇ": "甲",
    "ㄐㄧㄚˋ": "架",
    "ㄉㄤˋ": "荡",
    "ㄉㄤ": "当",
    "ㄎㄨㄥˋ": "控",
    "ㄏㄞˊ": "孩",
    "ㄕㄨˋ": "树",
    "ㄔㄚˋ": "岔",
    "ㄉㄠˋ": "到",
    "ㄉㄠˇ": "岛",
    "ㄓㄠˊ": "着",
}

# Normalize mixed English/tech terms and strip punctuation that causes Kokoro OOV stutters
PRONUNCIATION_RULES = [
    (r"\*\*", ""),
    (
        r"[\u4e00-\u9fff]\(([ㄅ-ㄩˊˇˋ˙]+)\)",
        lambda m: ZHUYIN_TO_HOMOPHONE.get(m.group(1), m.group(0)[0]),
    ),
    (r"CVE-(\d{4})-(\d+)", lambda m: f"C V E {m.group(1)}，{' '.join(m.group(2))}"),
    (r"\bPHP2Shell\b", "P H P two shell"),
    (r"\bPHP-FPM\b", "P H P F P M"),
    (r"\bphp-fpm\b", "P H P F P M"),
    (r"\bmod_php\b", "mod P H P"),
    (r"\bphp -v\b", "P H P 减 v"),
    (r"\bPHP\b", "P H P"),
    (r"\bWordPress\b", "word press"),
    (r"\bWorker\b", "worker"),
    (r"\bCVSS\b", "C V S S"),
    (r"\bRCE\b", "R C E"),
    (r"\bOOM\b", "O O M"),
    (r"\bUAF\b", "U A F"),
    (r"\bASLR\b", "A S L R"),
    (r"\bWAF\b", "W A F"),
    (r"\bEOL\b", "E O L"),
    (r"\bCLI\b", "C L I"),
    (r"\bPID\b", "P I D"),
    (r"\bAI\b", "A I"),
    (r"longjmp\(\)", "long jump"),
    (r"\blongjmp\b", "long jump"),
    (r"multipart/form-data", "multi part form data"),
    (r"memory_limit", "memory limit"),
    (r"Use-After-Free", "use after free"),
    (r"libphp\.so", "lib P H P 点 s o"),
    (r"\bzval\b", "z val"),
    (r"php\.ini", "P H P 点 ini"),
    (r"systemctl restart", "restart"),
    (r"(\d+)\.(\d+)\.(\d+)", lambda m: f"{m.group(1)}点{m.group(2)}点{m.group(3)}"),
    (r"(\d+)\.(\d+)", lambda m: f"{m.group(1)}点{m.group(2)}"),
    (r"[——…]+", "，"),
    (r"[（(]", "，"),
    (r"[）)]", "，"),
    (r"[『』「」]", ""),
    (r"，+", "，"),
]


def normalize_for_tts(text: str, to_simplified: bool = False) -> str:
    out = text
    for pattern, repl in PRONUNCIATION_RULES:
        out = re.sub(pattern, repl, out)
    if to_simplified:
        out = zhconv.convert(out, "zh-cn")
    return out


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
        "128k",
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


def build_kokoro_tts(project_root: Path):
    import sherpa_onnx

    model_dir = project_root / "models" / "kokoro-int8-multi-lang-v1_1"
    if not model_dir.exists():
        model_dir = project_root / "models" / "kokoro-int8-multi-lang-v1_0"
    if not model_dir.exists():
        raise FileNotFoundError(f"Kokoro model directory not found: {model_dir}")

    tts_config = sherpa_onnx.OfflineTtsConfig(
        model=sherpa_onnx.OfflineTtsModelConfig(
            kokoro=sherpa_onnx.OfflineTtsKokoroModelConfig(
                model=str(model_dir / "model.int8.onnx"),
                voices=str(model_dir / "voices.bin"),
                tokens=str(model_dir / "tokens.txt"),
                data_dir=str(model_dir / "espeak-ng-data"),
                dict_dir=str(model_dir / "dict"),
                lexicon=f"{model_dir / 'lexicon-us-en.txt'},{model_dir / 'lexicon-zh.txt'}",
            ),
            num_threads=4,
            provider="cpu",
        ),
        rule_fsts=f"{model_dir / 'date-zh.fst'},{model_dir / 'number-zh.fst'},{model_dir / 'phone-zh.fst'}",
        max_num_sentences=4,
    )
    return sherpa_onnx.OfflineTts(tts_config)


async def synth_cue(
    text: str,
    out_path: Path,
    engine: str,
    kokoro_tts=None,
    sid: int = 50,
    speed: float = 1.08,
) -> float:
    if engine == "kokoro":
        spoken = normalize_for_tts(text, to_simplified=True)
        audio = kokoro_tts.generate(spoken, sid=sid, speed=speed)
        wav_path = out_path.with_suffix(".wav")
        sf.write(str(wav_path), audio.samples, samplerate=audio.sample_rate, subtype="PCM_16")
        subprocess.run(
            [
                FFMPEG,
                "-y",
                "-i",
                str(wav_path),
                "-ar",
                "24000",
                "-ac",
                "1",
                "-c:a",
                "libmp3lame",
                "-b:a",
                "160k",
                str(out_path),
            ],
            capture_output=True,
            check=True,
        )
        wav_path.unlink(missing_ok=True)
        return ffprobe_duration(out_path)

    spoken = normalize_for_tts(text, to_simplified=False)
    if engine == "macos":
        aiff_path = out_path.with_suffix(".aiff")
        subprocess.run(
            [SAY, "-v", MACOS_VOICE, "-r", MACOS_RATE, "-o", str(aiff_path), spoken],
            check=True,
        )
        subprocess.run(
            [
                FFMPEG,
                "-y",
                "-i",
                str(aiff_path),
                "-ar",
                "24000",
                "-ac",
                "1",
                "-c:a",
                "libmp3lame",
                "-b:a",
                "128k",
                str(out_path),
            ],
            capture_output=True,
            check=True,
        )
        aiff_path.unlink(missing_ok=True)
        return ffprobe_duration(out_path)

    import edge_tts

    communicate = edge_tts.Communicate(spoken, voice=VOICE, rate=RATE)
    await communicate.save(str(out_path))
    return ffprobe_duration(out_path)


async def generate_episode(
    episode_json_path: Path, engine: str, sid: int, speed: float
) -> None:
    project_root = Path(__file__).resolve().parent.parent
    episode = json.loads(episode_json_path.read_text(encoding="utf-8"))
    ep_id = episode["id"]
    public_ep_dir = project_root / "public" / "episodes" / ep_id
    scene_audio_dir = public_ep_dir / "audio"
    scene_audio_dir.mkdir(parents=True, exist_ok=True)

    kokoro_tts = build_kokoro_tts(project_root) if engine == "kokoro" else None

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

        engine_label = (
            f"Kokoro v1.0 Male Neural (sid={sid}, speed={speed})"
            if engine == "kokoro"
            else (f"macOS {MACOS_VOICE}" if engine == "macos" else f"Edge {VOICE}")
        )
        for scene in episode["scenes"]:
            sid_tag = scene["id"]
            print(f"[{sid_tag}] Synthesizing {len(scene['captions'])} cues with {engine_label}...")
            parts: list[Path] = [lead_sil]
            local_cursor = SCENE_LEAD_SEC
            updated_captions = []

            for idx, cue in enumerate(scene["captions"]):
                cue_mp3 = tmp / f"{sid_tag}_{idx:02d}.mp3"
                dur = await synth_cue(cue["text"], cue_mp3, engine, kokoro_tts, sid, speed)
                start_local = round(local_cursor, 3)
                end_local = round(local_cursor + dur, 3)

                updated_captions.append(
                    {
                        "startSec": start_local,
                        "endSec": end_local,
                        "text": cue["text"],
                    }
                )
                all_global_captions.append(
                    {
                        "startSec": round(global_cursor + start_local, 3),
                        "endSec": round(global_cursor + end_local, 3),
                        "text": cue["text"],
                    }
                )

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
                scene["data"]["pivotDurationSec"] = round(updated_captions[0]["endSec"] + 0.15, 2)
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

        episode_json_path.write_text(
            json.dumps(episode, ensure_ascii=False, indent=2) + "\n",
            encoding="utf-8",
        )

        print(f"\nDone! Full male voiceover: {full_mp3} ({full_dur:.2f}s = {full_dur/60:.2f} min)")
        print(f"Synced episode.json & {captions_file}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Generate synced voiceover for an episode.json")
    parser.add_argument("episode_json", help="Path to episode.json")
    parser.add_argument(
        "--engine",
        choices=["kokoro", "macos", "edge"],
        default="kokoro",
        help="TTS engine (default: kokoro local natural male voice)",
    )
    parser.add_argument(
        "--sid",
        type=int,
        default=60,
        help="Kokoro v1.1-zh speaker ID (58-102 are 45 native Chinese male speakers; default: 60)",
    )
    parser.add_argument("--speed", type=float, default=1.05, help="Kokoro speech speed (default: 1.05)")
    args = parser.parse_args()
    asyncio.run(generate_episode(Path(args.episode_json).resolve(), args.engine, args.sid, args.speed))
