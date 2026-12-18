#!/usr/bin/env python3
"""
Topic preference memory for the daily AI topic picker.

Stored in `.auth/topic-preferences.json`:
  focus            : standing search directions set with /focus (also searched every day)
  keyword_weights  : learned from 👍 符合 / 👎 不符合 / 選這題 (adjusts future ranking)
  rejected_keys    : normalized titles marked 👎 (never shown again)
  notes            : long-term suggestions (included in every production brief)
  feedback         : history of 👍 / 👎 marks
"""
from __future__ import annotations

import datetime as dt
import re

from common import PROJECT_ROOT, read_json, update_json

PREFS_FILE = PROJECT_ROOT / ".auth" / "topic-preferences.json"
PINNED_TOPICS_FILE = PROJECT_ROOT / ".auth" / "pinned-topics.json"
DEFAULT_PREFS = {
    "focus": [],
    "keyword_weights": {},
    "rejected_keys": [],
    "notes": [],
    "feedback": [],
}

# Chinese has no spaces, so Chinese keywords come from this dictionary; English words are tokenized.
ZH_KEYWORDS = [
    "免費", "上線", "開放", "推出", "教學", "代理", "助理", "小幫手", "隱私", "安全", "資安", "漏洞",
    "影片", "語音", "瀏覽器", "手機", "繪圖", "生圖", "翻譯", "搜尋", "辦公", "簡報", "程式", "寫程式",
    "詐騙", "個資", "外洩", "財報", "股價", "市值", "收購", "訴訟", "晶片", "輝達", "台積電", "政策",
    "法規", "醫療", "教育", "電商", "購物", "自動化", "工作流", "筆記", "眼鏡", "機器人", "汽車",
]
EN_STOPWORDS = {
    "the", "and", "for", "with", "that", "this", "from", "your", "you", "are", "how", "what", "new",
    "its", "has", "have", "will", "into", "about", "after", "more", "now", "can", "just", "says",
    "said", "over", "than", "out", "but", "not", "all", "via", "why", "who", "when", "news",
}


def norm_title(title: str) -> str:
    return re.sub(r"[\s\-–—|:：\[\]【】「」\"'.,!?，。！？]+", "", (title or "").lower())[:18]


def extract_keywords(title: str) -> list[str]:
    t = (title or "").lower()
    kws = [w for w in re.findall(r"[a-z][a-z0-9+.\-]{2,}", t) if w not in EN_STOPWORDS]
    kws += [k for k in ZH_KEYWORDS if k in t]
    seen: list[str] = []
    for k in kws:
        k = k.strip(".-")
        if k and k not in seen:
            seen.append(k)
    return seen[:12]


def load_prefs() -> dict:
    data = read_json(PREFS_FILE, {})
    for k, v in DEFAULT_PREFS.items():
        data.setdefault(k, list(v) if isinstance(v, list) else dict(v))
    return data


def _mutate(fn):
    def wrapper(d: dict):
        for k, v in DEFAULT_PREFS.items():
            d.setdefault(k, list(v) if isinstance(v, list) else dict(v))
        return fn(d)

    return update_json(PREFS_FILE, {}, wrapper)


def preference_score(title: str, prefs: dict) -> int:
    t = (title or "").lower()
    weights = prefs.get("keyword_weights", {})
    score = sum(int(weights.get(k, 0)) for k in extract_keywords(title))
    # Gentle nudge only: never let old brand weights drown out fresh trending topics of the week
    score = max(-6, min(6, score))
    for f in prefs.get("focus", []):
        terms = [x for x in re.split(r"[\s,，、]+", f.lower()) if x]
        if terms and all(x in t for x in terms):
            score += 6
        elif any(x in t for x in terms):
            score += 3
    return score


def is_rejected(title: str, prefs: dict) -> bool:
    return norm_title(title) in set(prefs.get("rejected_keys", []))


def record_feedback(topic: dict, verdict: str) -> None:
    """verdict: up (符合) | down (不符合) | pick (選這題)"""
    # 👎 is milder than 👍: the topic itself is hidden anyway, keywords only nudge ranking
    delta = {"up": 2, "down": -1, "pick": 1}[verdict]
    kws = extract_keywords(topic.get("title", ""))

    def fn(d: dict) -> None:
        w = d["keyword_weights"]
        for k in kws:
            w[k] = max(-10, min(10, int(w.get(k, 0)) + delta))
        key = norm_title(topic.get("title", ""))
        if verdict == "down" and key and key not in d["rejected_keys"]:
            d["rejected_keys"] = (d["rejected_keys"] + [key])[-300:]
        if verdict == "up" and key in d["rejected_keys"]:
            d["rejected_keys"].remove(key)
        if verdict in ("up", "down"):
            d["feedback"] = (
                d["feedback"]
                + [{"at": dt.datetime.now().isoformat(timespec="seconds"), "verdict": verdict,
                    "title": topic.get("title", ""), "keywords": kws}]
            )[-200:]

    _mutate(fn)
    if topic.get("pinned_id") and verdict in ("pick", "down"):
        mark_pinned_topic_status(topic["pinned_id"], "picked" if verdict == "pick" else "dismissed")


def load_pinned_topics(active_only: bool = True, prefs: dict | None = None) -> list[dict]:
    """Load custom queued topics that should appear in the daily Top-5 picker."""
    data = read_json(PINNED_TOPICS_FILE, {"topics": []})
    items = data.get("topics", []) if isinstance(data, dict) else []
    today = dt.date.today().isoformat()
    out: list[dict] = []
    for raw in items:
        if not isinstance(raw, dict) or not raw.get("title"):
            continue
        if active_only:
            if raw.get("status", "active") != "active":
                continue
            expires = str(raw.get("expires_on", "") or "").strip()
            if expires and expires < today:
                continue
            if prefs and is_rejected(raw["title"], prefs):
                continue
        item = dict(raw)
        item.setdefault("pinned_id", item.get("id") or norm_title(item["title"]))
        item.setdefault("source", "自訂企劃（已備藍圖）")
        item.setdefault("url", "")
        out.append(item)
    return out


def add_pinned_topic(topic: dict) -> dict:
    """Upsert a custom topic into `.auth/pinned-topics.json` as active."""
    title = (topic.get("title") or "").strip()
    if not title:
        raise ValueError("Pinned topic requires a non-empty title")
    pid = (topic.get("pinned_id") or topic.get("id") or norm_title(title)).strip()
    now = dt.datetime.now().isoformat(timespec="seconds")
    entry = {
        **topic,
        "pinned_id": pid,
        "title": title,
        "status": "active",
        "updated_at": now,
    }
    entry.setdefault("created_at", now)

    def fn(d: dict) -> dict:
        topics = d.setdefault("topics", [])
        for idx, existing in enumerate(topics):
            if existing.get("pinned_id") == pid or norm_title(existing.get("title", "")) == norm_title(title):
                topics[idx] = entry
                return entry
        topics.insert(0, entry)
        return entry

    return update_json(PINNED_TOPICS_FILE, {"topics": []}, fn)


def mark_pinned_topic_status(pinned_id_or_title: str, status: str) -> bool:
    """Mark a pinned topic as `picked` or `dismissed` so it does not keep repeating."""
    key = (pinned_id_or_title or "").strip()
    if not key:
        return False
    norm_key = norm_title(key)
    now = dt.datetime.now().isoformat(timespec="seconds")

    def fn(d: dict) -> bool:
        changed = False
        for item in d.setdefault("topics", []):
            if item.get("pinned_id") == key or norm_title(item.get("title", "")) == norm_key:
                item["status"] = status
                item["updated_at"] = now
                changed = True
        return changed

    return bool(update_json(PINNED_TOPICS_FILE, {"topics": []}, fn))


def set_focus(items: list[str]) -> list[str]:
    clean = [i.strip() for i in items if i.strip()][:8]

    def fn(d: dict):
        d["focus"] = clean
        return clean

    return _mutate(fn)


def add_note(text: str) -> None:
    def fn(d: dict) -> None:
        d["notes"] = (d["notes"] + [{"at": dt.datetime.now().isoformat(timespec="seconds"), "text": text.strip()}])[-20:]

    _mutate(fn)


def clear_notes() -> None:
    _mutate(lambda d: d.update({"notes": []}))


def reset_learning() -> None:
    _mutate(lambda d: d.update({"keyword_weights": {}, "rejected_keys": [], "feedback": []}))


def summary_lines(prefs: dict) -> list[str]:
    w = prefs.get("keyword_weights", {})
    liked = [k for k, v in sorted(w.items(), key=lambda kv: -kv[1]) if v > 0][:8]
    disliked = [k for k, v in sorted(w.items(), key=lambda kv: kv[1]) if v < 0][:8]
    notes = [n["text"] for n in prefs.get("notes", [])][-5:]
    ups = sum(1 for f in prefs.get("feedback", []) if f.get("verdict") == "up")
    downs = sum(1 for f in prefs.get("feedback", []) if f.get("verdict") == "down")
    return [
        f"🔎 每日固定搜尋方向：{'、'.join(prefs.get('focus', [])) or '（未設定）'}",
        f"👍 偏好關鍵字：{'、'.join(liked) or '（尚無）'}",
        f"👎 避開關鍵字：{'、'.join(disliked) or '（尚無）'}",
        f"📝 長期建議：{'；'.join(notes) or '（尚無）'}",
        f"📊 已標記：符合 {ups} 次／不符合 {downs} 次",
    ]
