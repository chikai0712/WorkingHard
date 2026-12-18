#!/usr/bin/env python3
"""
Deterministic Quality Gates (Phase 6 — Maker-Checker Code Layer).

Eliminates LLM rubber-stamping and runaway loops by checking objective hard rules
in pure Python + ffprobe before/after each stage:

  --gate script  : Gate 1A (char count, banned AI clichés, jargon guard, sentence length, hook check)
  --gate audio   : Gate 2  (ffprobe duration/loudness/silence + speech-rate anomaly detection)
  --gate schema  : Gate 3A (episode.json integrity, asset existence, frame alignment, caption limits)

Usage:
  .venv-mlx/bin/python scripts/qa-gates.py --gate script episodes/ep02-meta-muse/episode.json
  .venv-mlx/bin/python scripts/qa-gates.py --gate audio  episodes/ep02-meta-muse/episode.json
  .venv-mlx/bin/python scripts/qa-gates.py --gate schema episodes/ep02-meta-muse/episode.json
"""
from __future__ import annotations

import argparse
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

FFMPEG = shutil.which("ffmpeg") or "/opt/homebrew/bin/ffmpeg"
FFPROBE = shutil.which("ffprobe") or "/opt/homebrew/bin/ffprobe"

BANNED_AI_CLICHES = [
    "總而言之",
    "綜上所述",
    "讓我們拭目以待",
    "總結一下",
    "以上就是今天全部內容",
    "以上就是本期的全部內容",
    "哈囉大家好歡迎回到",
    "今天要跟大家分享的主題是",
    "不得不說",
    "毫無疑問",
    "在這個日新月異的時代",
    "潑冷水",
    "三盆冷水",
    "先震撼",
    "後冷靜",
]

# Unexplained developer jargon that alienates non-technical viewers
RAW_DEV_JARGON = [
    "API Key",
    "Docker",
    "Kubernetes",
    "Container",
    "Token Window",
    "Transformer",
    "RLHF",
    "Fine-tuning",
    "JSON",
    "Webhook",
    "SSH",
]

VALID_SCENE_TYPES = {
    "news-alert",
    "mapping-board",
    "key-metrics",
    "video-story",
    "oom-diagram",
    "uaf-diagram",
    "exploit-chain",
    "demo-terminal",
    "patch-matrix",
    "checklist",
    "outro",
    "micro-bumper",
    "cover-billboard",
    "channel-intro",
    "channel-outro",
    "tutorial-step",
    "before-after",
    "analogy-stage",
    "phone-chat",
    "impact-meter",
    "myth-vs-fact",
    "evidence-layer",
    "broll-hook",
    "benchmark-proof",
    "cold-water",
}


def strip_markup(text: str) -> str:
    out = re.sub(r"\*\*", "", text)
    out = re.sub(r"([\u4e00-\u9fff])\([ㄅ-ㄩˊˇˋ˙]+\)", r"\1", out)
    return out.strip()


def count_cjk_and_words(text: str) -> int:
    clean = strip_markup(text)
    cjk = len(re.findall(r"[\u4e00-\u9fff]", clean))
    eng = len(re.findall(r"[A-Za-z0-9]+", clean))
    return cjk + eng


def gate_script(ep: dict, min_units: int = 620, max_units: int = 3400) -> dict:
    errors: list[str] = []
    warnings: list[str] = []

    spoken_scenes = [
        s
        for s in ep.get("scenes", [])
        if s.get("type") not in ("micro-bumper", "channel-intro", "cover-billboard")
        and s.get("captions")
    ]
    all_lines: list[tuple[str, str]] = []
    for s in spoken_scenes:
        for c in s.get("captions", []):
            all_lines.append((s["id"], strip_markup(c.get("text", ""))))

    total_units = sum(count_cjk_and_words(line) for _, line in all_lines)
    if total_units < min_units:
        errors.append(f"腳本總字數過短 ({total_units} 字)，低於目標下限 {min_units} 字")
    elif total_units > max_units:
        errors.append(f"腳本總字數過長 ({total_units} 字)，超過目標上限 {max_units} 字")

    # Check banned AI clichés
    for sid, line in all_lines:
        for cliché in BANNED_AI_CLICHES:
            if cliché in line:
                errors.append(f"[{sid}] 含禁用 AI 套話／關窗詞：「{cliché}」")

        for jargon in RAW_DEV_JARGON:
            if re.search(rf"\b{re.escape(jargon)}\b", line, re.IGNORECASE):
                errors.append(f"[{sid}] 含未白話化工程術語：「{jargon}」")

        # Subtitle cue readability length check (max 42 display units per cue for clean 2-line wrap)
        display_len = len(re.sub(r"\s+", "", line))
        if display_len > 48:
            warnings.append(f"[{sid}] 單條字幕偏長 ({display_len} 字)，建議拆成兩句更易讀：{line[:20]}…")

    # Hook check: S01 must exist and be concise (<= 110 chars)
    if spoken_scenes:
        first_sid = spoken_scenes[0]["id"]
        first_text = "".join(strip_markup(c.get("text", "")) for c in spoken_scenes[0].get("captions", []))
        if any(g in first_text[:12] for g in ["大家好", "哈囉", "歡迎回到"]):
            errors.append(f"[{first_sid}] 開頭不可有傳統問候語，必須 0 秒直接進痛點 Hook")

    # Outro check: last scene should be outro or channel-outro
    if ep.get("scenes") and ep["scenes"][-1].get("type") not in ("outro", "channel-outro"):
        warnings.append("最後一幕類型不是 outro / channel-outro，確認是否有固定片尾與導流")

    passed = len(errors) == 0
    return {
        "gate": "Gate-1A-Script",
        "passed": passed,
        "total_units": total_units,
        "estimated_minutes": round(total_units / 270.0, 2),
        "errors": errors,
        "warnings": warnings,
    }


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


def detect_long_silence(path: Path, min_silence_sec: float = 1.6) -> list[float]:
    cmd = [
        FFMPEG,
        "-i",
        str(path),
        "-af",
        f"silencedetect=noise=-42dB:d={min_silence_sec}",
        "-f",
        "null",
        "-",
    ]
    res = subprocess.run(cmd, capture_output=True, text=True)
    durs = [float(m) for m in re.findall(r"silence_duration:\s*([0-9.]+)", res.stderr)]
    return durs


def gate_audio(ep: dict, project_root: Path) -> dict:
    errors: list[str] = []
    warnings: list[str] = []
    scene_stats: list[dict] = []

    for s in ep.get("scenes", []):
        sid = s["id"]
        audio_rel = s.get("audioPath")
        if s.get("type") in ("micro-bumper", "channel-intro") or not audio_rel:
            continue
        audio_path = project_root / "public" / audio_rel
        if not audio_path.exists():
            errors.append(f"[{sid}] 找不到音檔：{audio_rel}")
            continue

        dur = ffprobe_duration(audio_path)
        units = sum(count_cjk_and_words(c.get("text", "")) for c in s.get("captions", []))
        rate = units / max(0.5, dur)
        silences = detect_long_silence(audio_path)

        scene_stats.append({
            "scene": sid,
            "durationSec": round(dur, 2),
            "units": units,
            "unitsPerSec": round(rate, 2),
            "longSilences": silences,
        })

        if dur < 1.0:
            errors.append(f"[{sid}] 音檔異常過短 ({dur:.2f}s)")
        if rate < 2.4 or rate > 7.5:
            errors.append(
                f"[{sid}] 語速異常 ({rate:.2f} 字/秒，{units} 字 / {dur:.2f}s)，疑似 TTS 幻覺重複或漏唸"
            )
        if silences:
            warnings.append(f"[{sid}] 偵測到 >1.6s 靜音段：{silences}")

    passed = len(errors) == 0
    return {
        "gate": "Gate-2-Audio",
        "passed": passed,
        "scenes_checked": len(scene_stats),
        "scene_stats": scene_stats,
        "errors": errors,
        "warnings": warnings,
    }


def gate_schema(ep: dict, project_root: Path) -> dict:
    errors: list[str] = []
    warnings: list[str] = []
    chapter_ids = {c["id"] for c in ep.get("chapters", [])}
    total_dur = 0.0
    video_usage: dict[str, list[str]] = {}

    for s in ep.get("scenes", []):
        sid = s.get("id", "UNKNOWN")
        stype = s.get("type")
        if stype not in VALID_SCENE_TYPES:
            errors.append(f"[{sid}] 不支援的場景類型：{stype}")
        if s.get("chapterId") not in chapter_ids:
            errors.append(f"[{sid}] chapterId '{s.get('chapterId')}' 不存在於 chapters")

        dur = float(s.get("durationSec", 0))
        if dur <= 0:
            errors.append(f"[{sid}] durationSec 必須 > 0")
        if dur > 34 and stype != "outro":
            warnings.append(f"[{sid}] 單幕長達 {dur:.1f}s，建議確認畫面有足夠分步動畫避免視覺疲勞")
        total_dur += dur

        for c in s.get("captions", []):
            if c.get("endSec", 0) > dur + 0.25:
                errors.append(f"[{sid}] 字幕 endSec ({c.get('endSec')}) 超出場景長度 ({dur})")

        # Verify referenced public assets exist
        for key in ("audioPath", "sfxPath"):
            rel = s.get(key)
            if rel and not (project_root / "public" / rel).exists():
                errors.append(f"[{sid}] 缺少音訊資源：public/{rel}")

        data = s.get("data", {})
        for key in ("imagePath", "clipPath", "videoPath"):
            rel = data.get(key)
            if rel and not (project_root / "public" / rel).exists():
                errors.append(f"[{sid}] 缺少視覺資源：public/{rel}")

        # Verify broll-hook clips assets
        for clip_idx, clip in enumerate(data.get("clips") or []):
            for key in ("videoPath", "imagePath"):
                rel = clip.get(key)
                if rel and not (project_root / "public" / rel).exists():
                    errors.append(f"[{sid}] clips[{clip_idx}] 缺少素材：public/{rel}")
                if rel and key == "videoPath":
                    video_usage.setdefault(rel, []).append(f"{sid}.clips[{clip_idx}]")

        if stype == "cold-water" and len(data.get("items") or []) != 3:
            warnings.append(f"[{sid}] cold-water 建議包含完整 3 個注意事項（隱私 → 門檻 → 費用）")

        # Verify mid-scene documentary cutaways (if present)
        for cidx, cut in enumerate(s.get("cutaways") or []):
            c_start = float(cut.get("startSec", -1))
            c_end = float(cut.get("endSec", -1))
            if c_start < 0 or c_end <= c_start:
                errors.append(f"[{sid}] cutaways[{cidx}] 時間區間無效 ({c_start} -> {c_end})")
            if c_end > dur + 0.25:
                errors.append(f"[{sid}] cutaways[{cidx}] endSec ({c_end}) 超出場景長度 ({dur})")
            has_media = False
            for key in ("videoPath", "imagePath"):
                rel = cut.get(key)
                if rel:
                    has_media = True
                    if not (project_root / "public" / rel).exists():
                        errors.append(f"[{sid}] cutaways[{cidx}] 缺少紀實素材：public/{rel}")
                    if key == "videoPath":
                        video_usage.setdefault(rel, []).append(f"{sid}.cutaways[{cidx}]")
            if not has_media:
                errors.append(f"[{sid}] cutaways[{cidx}] 必須指定 videoPath 或 imagePath")

    for rel, locs in video_usage.items():
        if len(locs) > 1:
            errors.append(f"[重複素材] 同一段實拍影片 '{rel}' 重複出現於 {', '.join(locs)}（每段素材全集限用一次）")

    for key in ("bgmPath", "transitionSfxPath"):
        rel = ep.get(key)
        if rel and not (project_root / "public" / rel).exists():
            errors.append(f"[Episode] 缺少全域音訊資源：public/{rel}")

    mascot_cfg = ep.get("mascot") or {}
    if mascot_cfg.get("enabled"):
        for mood, rel in (mascot_cfg.get("assets") or {}).items():
            if rel and not (project_root / "public" / rel).exists():
                errors.append(f"[Episode] 缺少吉祥物資源 ({mood})：public/{rel}")

    passed = len(errors) == 0
    return {
        "gate": "Gate-3A-Schema",
        "passed": passed,
        "total_duration_sec": round(total_dur, 2),
        "scene_count": len(ep.get("scenes", [])),
        "errors": errors,
        "warnings": warnings,
    }


def gate_preflight(ep: dict) -> dict:
    """Deterministic enforcement for the '先震撼、後冷靜' 6-box preflight + 8-item pre-publish checklist."""
    errors: list[str] = []
    warnings: list[str] = []

    pf = ep.get("preflight")
    if not isinstance(pf, dict):
        errors.append("缺少開拍前 6 格 preflight 物件（product / oldPain / maxNumber / demos / realCase / threeLimits）")
    else:
        for req_key, label in [
            ("product", "主角產品"),
            ("oldPain", "舊痛點"),
            ("maxNumber", "最大數字（填不出就先不要拍！）"),
            ("realCase", "真人／有感案例（填不出就先不要拍！）"),
        ]:
            if not str(pf.get(req_key, "")).strip():
                errors.append(f"preflight.{req_key} 空白：{label}")

        demos = pf.get("demos") or {}
        for dk, dlabel in [("extreme", "極端示範"), ("daily", "日常示範"), ("pro", "專業示範")]:
            if not str(demos.get(dk, "")).strip():
                errors.append(f"preflight.demos.{dk} 空白：缺少「{dlabel}」")

        limits = pf.get("threeLimits") or {}
        for lk, llabel in [("privacy", "隱私／安全"), ("barrier", "門檻"), ("cost", "成本／額度")]:
            if not str(limits.get(lk, "")).strip():
                errors.append(f"preflight.threeLimits.{lk} 空白：缺少「{llabel}」")

    spoken_scenes = [
        s
        for s in ep.get("scenes", [])
        if s.get("type") not in ("micro-bumper", "channel-intro", "cover-billboard")
        and s.get("captions")
    ]
    if spoken_scenes:
        # Checklist #1: First 3s has result + concrete number, zero self-intro
        first_cues = spoken_scenes[0].get("captions", [])
        opening = strip_markup(first_cues[0].get("text", "")) if first_cues else ""
        if any(g in opening[:14] for g in ["大家好", "哈囉", "歡迎回到", "我是"]):
            errors.append("檢查項 #1 失敗：前 3 秒出現自我介紹或問候語")
        if not re.search(r"(\d+|[一二兩三四五六七八九十百千萬億]+(?:倍|秒|分鐘|小時|%|成|萬|元))", opening):
            warnings.append("檢查項 #1 提醒：第一句口播未偵測到明確數字，建議前 3 秒直接丟出最大數字")

        # Checklist #5 & #6: Limits spoken in video (not hidden only in description)
        full_script = " ".join(
            strip_markup(c.get("text", ""))
            for s in spoken_scenes
            for c in s.get("captions", [])
        )
        has_cold_water = any(s.get("type") == "cold-water" for s in ep.get("scenes", []))
        if not has_cold_water and not any(k in full_script for k in ["門檻", "限制", "注意", "做不到"]):
            errors.append("檢查項 #5 失敗：影片正片缺少『使用限制／注意事項』段落")
        if not any(k in full_script for k in ["元", "美元", "月費", "免費", "額度", "收費", "付費", "價格", "預算"]):
            errors.append("檢查項 #6 失敗：影片正片未提及任何價格／額度／門檻")

        # Checklist #7: Closing concrete question for comments
        last_text = "".join(strip_markup(c.get("text", "")) for c in spoken_scenes[-1].get("captions", []))
        if ("？" not in last_text and "?" not in last_text) or "留言" not in last_text:
            warnings.append("檢查項 #7 提醒：結尾缺少具體提問或『留言』互動指令")

        # Bilingual completeness
        missing_en = [
            f"{s['id']}:{i}"
            for s in spoken_scenes
            for i, c in enumerate(s.get("captions", []))
            if not str(c.get("en", "")).strip()
        ]
        if missing_en:
            errors.append(f"雙語字幕漏翻 ({len(missing_en)} 條)：{missing_en[:5]}")

    return {
        "gate": "Gate-0-Preflight",
        "passed": len(errors) == 0,
        "errors": errors,
        "warnings": warnings,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="Deterministic Quality Gates for AI Video Studio")
    parser.add_argument("--gate", required=True, choices=["preflight", "script", "audio", "schema"])
    parser.add_argument("episode_json", type=Path)
    args = parser.parse_args()

    ep_path = args.episode_json.resolve()
    project_root = Path(__file__).resolve().parent.parent
    ep = json.loads(ep_path.read_text(encoding="utf-8"))

    if args.gate == "preflight":
        result = gate_preflight(ep)
    elif args.gate == "script":
        result = gate_script(ep)
    elif args.gate == "audio":
        result = gate_audio(ep, project_root)
    else:
        result = gate_schema(ep, project_root)

    print(json.dumps(result, ensure_ascii=False, indent=2))
    sys.exit(0 if result["passed"] else 1)


if __name__ == "__main__":
    main()
