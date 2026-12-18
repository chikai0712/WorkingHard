#!/usr/bin/env python3
"""Shared configuration & metadata helpers for the Google Drive -> Telegram -> YouTube + Threads pipeline."""
from __future__ import annotations

import contextlib
import json
import os
import re
import shutil
import sys
import tempfile
import threading
from pathlib import Path
from typing import Any, Callable

PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent

# Meta Graph API version shared by Facebook scripts (override via .env.local META_GRAPH_API_VERSION).
# v21.0 is removed on 2027-01-21, so default to a current version.
DEFAULT_META_GRAPH_API_VERSION = "v25.0"


def configure_windows_safe_stdio() -> None:
    """Prevent cp950 UnicodeEncodeError & pythonw.exe None-stdout crashes on Windows."""
    log_dir = PROJECT_ROOT / ".auth" / "logs"
    if sys.stdout is None or sys.stderr is None:
        try:
            log_dir.mkdir(parents=True, exist_ok=True)
            log_fh = open(log_dir / "tgbot.log", "a", encoding="utf-8", buffering=1)
            if sys.stdout is None:
                sys.stdout = log_fh
            if sys.stderr is None:
                sys.stderr = log_fh
        except Exception:
            pass
    for stream in (sys.stdout, sys.stderr):
        if stream is not None and hasattr(stream, "reconfigure"):
            try:
                stream.reconfigure(encoding="utf-8", errors="replace")
            except Exception:
                pass


configure_windows_safe_stdio()


# On Windows the bot runs under pythonw.exe (no console); without this flag every child
# python.exe would flash a black console window.
NO_WINDOW_FLAGS = 0x08000000 if os.name == "nt" else 0  # subprocess.CREATE_NO_WINDOW


def utf8_subprocess_env() -> dict[str, str]:
    """Return process environment forcing UTF-8 I/O for child Python processes on Windows."""
    env = os.environ.copy()
    env["PYTHONUTF8"] = "1"
    env["PYTHONIOENCODING"] = "utf-8"
    return env


def get_py_bin() -> str:
    """Cross-platform virtualenv python resolver (Windows .venv/Scripts/python.exe + macOS/Linux .venv/bin/python)."""
    candidates = [
        PROJECT_ROOT / ".venv" / "Scripts" / "python.exe",
        PROJECT_ROOT / ".venv" / "bin" / "python",
        PROJECT_ROOT / ".venv" / "bin" / "python3",
    ]
    for p in candidates:
        if p.exists():
            return str(p)
    return sys.executable


def find_agentapi_bin() -> str:
    """Locate Antigravity `agentapi` CLI on macOS, Linux, or Windows."""
    found = shutil.which("agentapi") or shutil.which("agentapi.exe")
    if found:
        return found
    home = Path.home()
    local_app = Path(os.environ.get("LOCALAPPDATA", str(home / "AppData" / "Local")))
    candidates = [
        home / ".gemini" / "antigravity" / "bin" / "agentapi.exe",
        home / ".gemini" / "antigravity" / "bin" / "agentapi",
        local_app / "Programs" / "Antigravity" / "resources" / "app" / "bin" / "agentapi.exe",
        local_app / "Programs" / "Antigravity" / "bin" / "agentapi.exe",
    ]
    for cand in candidates:
        if cand.exists():
            return str(cand)
    return ""


def load_env_local() -> dict[str, str]:
    env_map: dict[str, str] = {}
    env_file = PROJECT_ROOT / ".env.local"
    if env_file.exists():
        for raw in env_file.read_text(encoding="utf-8").splitlines():
            line = raw.strip()
            if not line or line.startswith("#") or "=" not in line:
                continue
            k, v = line.split("=", 1)
            env_map[k.strip()] = v.strip().strip('"').strip("'")
    # Allow explicit process env vars to override .env.local
    for k, v in env_map.items():
        os.environ.setdefault(k, v)
    return {**env_map, **{k: os.environ[k] for k in env_map if k in os.environ}}


def require_env(env: dict[str, str], key: str) -> str:
    val = env.get(key, "").strip()
    if not val:
        raise SystemExit(
            f"❌ 缺少設定值 `{key}`！請先在 `{PROJECT_ROOT / '.env.local'}` 填入（參考 scripts/publish/SETUP_GUIDE.md）。"
        )
    return val


def build_publish_payload(episode_json_path: Path) -> dict:
    ep = json.loads(episode_json_path.read_text(encoding="utf-8"))
    ep_id = ep["id"]
    ep_dir = episode_json_path.parent
    pack_path = ep_dir / "YOUTUBE_PUBLISH_PACK.md"
    outputs = ep.get("outputs") or {}
    publish_cfg = ep.get("publish") or {}

    # Resolve video, shorts & thumbnail output paths.
    # Preferred: an `"outputs": {"video": "out/x.mp4", "shorts": ..., "thumbnail": ...}` block in episode.json.
    if outputs.get("video"):
        video_path = PROJECT_ROOT / outputs["video"]
        shorts_path = PROJECT_ROOT / outputs.get("shorts", f"out/{ep_id}-shorts.mp4")
        thumb_path = PROJECT_ROOT / outputs.get("thumbnail", f"out/{ep_id}-thumbnail.png")
    elif ep_id == "ep02-meta-muse-10min":  # legacy special case (prefer the outputs block above)
        video_path = PROJECT_ROOT / "out" / "ep02-meta-muse-10min-tutorial.mp4"
        shorts_path = PROJECT_ROOT / "out" / "ep02-meta-muse-shorts.mp4"
        thumb_path = PROJECT_ROOT / "out" / "ep02-meta-muse-thumbnail.png"
    else:
        video_path = PROJECT_ROOT / "out" / f"{ep_id}.mp4"
        shorts_path = PROJECT_ROOT / "out" / f"{ep_id}-shorts.mp4"
        thumb_path = PROJECT_ROOT / "out" / f"{ep_id}-thumbnail.png"

    title = ep.get("title", ep_id)
    description = f"{title}\n\n頻道：{ep.get('channelName', 'AI 條條通')}"
    tags = ["AI 條條通", "AI 教學", "AI 工具", "免費 AI", "AI 隱私安全"]

    social_post_override = ""

    if pack_path.exists():
        md = pack_path.read_text(encoding="utf-8")
        # Extract primary title: support BOTH legacy (`1. **...** \`...\``) and modern (`## 🎯 主標題\n\`...\``)
        m_title = re.search(r"##\s*🎯\s*主標題[^\n]*\n+`([^`]+)`", md) or re.search(
            r"1\.\s*\*\*.*?\*\*\s*`([^`]+)`", md
        )
        if m_title:
            title = m_title.group(1).strip()

        # Extract description + chapters section (legacy `## 2. 影片簡介` OR modern `## 📝 影片簡介`)
        m_desc = re.search(
            r"##\s*(?:2\.|📝)\s*影片簡介[^\n]*\n([\s\S]+?)(?:\n---\n+##\s*(?:📌|🏷️|📣|3\.|4\.)|\n##\s*(?:3\.|📌|🏷️|📣)|\Z)",
            md,
        )
        if m_desc:
            description = m_desc.group(1).strip()

        # Extract tags (legacy `## 4. 建議標籤` OR modern `## 🏷️ ... 標籤`)
        m_tags = re.search(
            r"##\s*(?:4\.\s*建議標籤|🏷️[^\n]*標籤)[^\n]*\n([\s\S]+?)(?:\n---|\n##\s|\Z)",
            md,
        )
        if m_tags:
            raw_tags = m_tags.group(1).strip().strip("`")
            tags = [t.strip(" `\n\r") for t in raw_tags.split(",") if t.strip(" `\n\r")]

        # Optional dedicated social post copy (`## 📣 貼文文案`, following 「先震撼、後冷靜」 template)
        m_social = re.search(
            r"##\s*📣\s*貼文文案[^\n]*\n([\s\S]+?)(?:\n---|\n##\s|\Z)",
            md,
        )
        if m_social:
            social_post_override = m_social.group(1).strip()

    # Generate concise high-CTR Threads & Facebook copy (prefer explicit 📣 貼文文案 when present)
    if social_post_override:
        threads_text = re.sub(r"完整整理在這裡：\[連結\]\s*", "", social_post_override).strip()
        # Keep FB body 100% link-free (anti-throttling); actual YT URL goes into delayed 1st comment!
        fb_clean = re.sub(r"https?://\S+", "", threads_text).strip()
        fb_caption = (
            f"{fb_clean}\n\n"
            f"👇 完整雙語教學影片連結放在「第一則留言」，點進去直接看！"
        )
    else:
        intro_lines = [
            ln.strip()
            for ln in description.splitlines()
            if ln.strip() and not ln.strip().startswith(("⏱️", "00:", "#", "🛡️", "---"))
        ]
        summary_snippet = "\n".join(intro_lines[:2])
        if len(summary_snippet) > 220:
            summary_snippet = summary_snippet[:217].rstrip() + "..."
        threads_text = (
            f"🔥 AI 條條通新片｜{title}\n\n"
            f"{summary_snippet}\n\n"
            f"👇 完整白話圖解＋雙語字幕教學看這支 YouTube："
        )
        fb_caption = (
            f"🔥 {title}\n\n"
            f"{summary_snippet}\n\n"
            f"👇 完整白話圖解＋中英雙語字幕影片連結放在「第一則留言」，點進去直接看！\n"
            f"#AI條條通 #AI工具 #AI教學 #白話科技"
        )

    return {
        "episode_id": ep_id,
        "episode_json": str(episode_json_path.resolve()),
        "title": sanitize_youtube_text(title, 100),
        "description": sanitize_youtube_text(description, 5000, by_bytes=True),
        "tags": [sanitize_youtube_text(t, 100) for t in tags[:15]],
        # Videos use voice-clone TTS + AI generated imagery -> declare altered/synthetic content by default.
        "contains_synthetic_media": bool(publish_cfg.get("containsSyntheticMedia", True)),
        "video_path": str(video_path),
        "shorts_path": str(shorts_path) if shorts_path.exists() else "",
        "thumbnail_path": str(thumb_path) if thumb_path.exists() else "",
        "threads_intro": threads_text,
        "facebook_caption": fb_caption,
    }


# ------------------------------------------------------------------------------
# YouTube metadata safety
# ------------------------------------------------------------------------------
def sanitize_youtube_text(text: str, limit: int, by_bytes: bool = False) -> str:
    """YouTube rejects `<` / `>` in titles & descriptions; also enforce length limits
    (title 100 chars, description 5000 bytes)."""
    cleaned = (text or "").replace("<", "‹").replace(">", "›")
    if not by_bytes:
        return cleaned[:limit]
    encoded = cleaned.encode("utf-8")
    if len(encoded) <= limit:
        return cleaned
    return encoded[:limit].decode("utf-8", errors="ignore").rstrip()


# ------------------------------------------------------------------------------
# Cross-process + cross-thread locked JSON state (pending-jobs.json etc.)
# ------------------------------------------------------------------------------
_THREAD_LOCK = threading.RLock()


@contextlib.contextmanager
def file_lock(target: Path):
    """Exclusive lock on `<target>.lock`, safe across threads and processes (macOS / Linux / Windows)."""
    lock_path = target.with_name(target.name + ".lock")
    lock_path.parent.mkdir(parents=True, exist_ok=True)
    with _THREAD_LOCK:
        fh = open(lock_path, "a+")
        try:
            if os.name == "nt":
                import msvcrt

                fh.seek(0)
                while True:
                    try:
                        msvcrt.locking(fh.fileno(), msvcrt.LK_LOCK, 1)
                        break
                    except OSError:
                        continue
            else:
                import fcntl

                fcntl.flock(fh.fileno(), fcntl.LOCK_EX)
            yield
        finally:
            try:
                if os.name == "nt":
                    import msvcrt

                    fh.seek(0)
                    msvcrt.locking(fh.fileno(), msvcrt.LK_UNLCK, 1)
                else:
                    import fcntl

                    fcntl.flock(fh.fileno(), fcntl.LOCK_UN)
            finally:
                fh.close()


def read_json(path: Path, default: Any) -> Any:
    if path.exists():
        try:
            return json.loads(path.read_text(encoding="utf-8"))
        except Exception:
            return default
    return default


def write_json_atomic(path: Path, obj: Any) -> None:
    """Write to a temp file then os.replace(), so a crash never leaves half-written JSON."""
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp = tempfile.mkstemp(prefix=path.name + ".", suffix=".tmp", dir=str(path.parent))
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as fh:
            fh.write(json.dumps(obj, ensure_ascii=False, indent=2) + "\n")
        os.replace(tmp, path)
    except Exception:
        with contextlib.suppress(Exception):
            os.unlink(tmp)
        raise


def update_json(path: Path, default: Any, mutator: Callable[[Any], Any]) -> Any:
    """Locked read-modify-write. `mutator(data)` edits data in place and may return a value."""
    with file_lock(path):
        data = read_json(path, default)
        result = mutator(data)
        write_json_atomic(path, data)
        return result


# ------------------------------------------------------------------------------
# Structured results between publish scripts (no more parsing stdout for "{")
# ------------------------------------------------------------------------------
RESULT_FILE_ENV = "PUBLISH_RESULT_FILE"


def emit_result(obj: dict) -> None:
    """Print the result for humans, and also write it to $PUBLISH_RESULT_FILE when a parent process asks."""
    print(json.dumps(obj, ensure_ascii=False, indent=2), flush=True)
    target = os.environ.get(RESULT_FILE_ENV, "").strip()
    if target:
        write_json_atomic(Path(target), obj)


def run_json_step(args: list[str], timeout: int | None = None) -> dict:
    """Run a publish sub-script and return the dict it passed to emit_result().
    Raises RuntimeError with the tail of its output on failure."""
    import subprocess

    fd, result_path = tempfile.mkstemp(prefix="publish-result-", suffix=".json")
    os.close(fd)
    os.unlink(result_path)
    env = utf8_subprocess_env()
    env[RESULT_FILE_ENV] = result_path
    try:
        proc = subprocess.run(
            args,
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            env=env,
            timeout=timeout,
            creationflags=NO_WINDOW_FLAGS,
        )
        if proc.returncode != 0:
            detail = (proc.stderr or proc.stdout or f"exit {proc.returncode}").strip()[-1200:]
            raise RuntimeError(detail)
        if not os.path.exists(result_path):
            raise RuntimeError(f"子程序未回傳結果：{(proc.stdout or '').strip()[-400:]}")
        return json.loads(Path(result_path).read_text(encoding="utf-8"))
    finally:
        with contextlib.suppress(Exception):
            os.unlink(result_path)


# ------------------------------------------------------------------------------
# .env.local in-place update (used to persist refreshed tokens)
# ------------------------------------------------------------------------------
def set_env_local_value(key: str, value: str) -> None:
    env_file = PROJECT_ROOT / ".env.local"
    with file_lock(env_file):
        lines = env_file.read_text(encoding="utf-8").splitlines() if env_file.exists() else []
        out, done = [], False
        for raw in lines:
            stripped = raw.strip()
            if not stripped.startswith("#") and "=" in stripped and stripped.split("=", 1)[0].strip() == key:
                out.append(f"{key}={value}")
                done = True
            else:
                out.append(raw)
        if not done:
            out.append(f"{key}={value}")
        tmp = env_file.with_name(env_file.name + ".tmp")
        tmp.write_text("\n".join(out) + "\n", encoding="utf-8")
        with contextlib.suppress(Exception):
            os.chmod(tmp, 0o600)
        os.replace(tmp, env_file)
    os.environ[key] = value


def refuse_inside_agent_run(action: str = "發布") -> None:
    """AI agent jobs (Claude Code / Antigravity fallback runner) set AIVS_AGENT_RUN=1.
    Publishing must only happen after the human approves in Telegram, so refuse here."""
    if os.environ.get("AIVS_AGENT_RUN") == "1":
        raise SystemExit(
            f"⛔ 這是 AI 自動產片流程，不允許直接{action}。請執行 submit-for-review.py 送審，由使用者在 Telegram 核准後才會發布。"
        )


def meta_graph_api_base(env: dict[str, str]) -> str:
    ver = (env.get("META_GRAPH_API_VERSION", "") or DEFAULT_META_GRAPH_API_VERSION).strip()
    if not ver.startswith("v"):
        ver = "v" + ver
    return f"https://graph.facebook.com/{ver}"
