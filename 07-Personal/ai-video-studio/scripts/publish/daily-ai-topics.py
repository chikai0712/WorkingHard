#!/usr/bin/env python3
"""
Daily Top-5 Hot AI Topics Scout & Telegram Picker (Past-7-Days Trending Edition).

Fetches fresh AI news from the PAST 7 DAYS across high-signal Taiwan tech media,
global AI outlets, Hacker News trending stories, Bilibili AI radar, and real-publisher
Google News feeds (extracting the actual publisher name & date — never printing "Google News").

Key ranking principles:
  1. Strict 7-day freshness cutoff (drops stale articles older than 7 days).
  2. Real multi-source heat clustering (boosts stories covered by multiple outlets this week,
     while deduplicating near-duplicate rewrites of the same press release).
  3. Per-product diversity cap (max 1 item per primary AI tool/brand in Daily Top-5).
  4. Context-aware, non-repeating video angles (no repetitive "開關" spam; privacy/security
     angles are only suggested when the story is genuinely about security/privacy).
  5. Strict relevance in `--want` mode (requires matching the specific topic/feature, not
     just generic brand words like Meta/Muse/代理).

Usage:
  .venv/bin/python scripts/publish/daily-ai-topics.py --send
  .venv/bin/python scripts/publish/daily-ai-topics.py --send --query "Claude Code"
  .venv/bin/python scripts/publish/daily-ai-topics.py --send --want "靠對話就能生成專屬應用程式的 AI 工具"
  .venv/bin/python scripts/publish/daily-ai-topics.py --dry-run
"""
from __future__ import annotations

import argparse
import datetime as dt
import email.utils
import hashlib
import html
import json
import re
import time
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from pathlib import Path

from common import PROJECT_ROOT, load_env_local, require_env
from topic_prefs import extract_keywords, is_rejected, load_pinned_topics, load_prefs, norm_title, preference_score
import bilibili_source

DEFAULT_MAX_AGE_DAYS = 7
TOPIC_BATCHES_FILE = PROJECT_ROOT / ".auth" / "topic-batches.json"


def bilibili_enabled() -> bool:
    return (load_env_local().get("BILIBILI_TOPICS", "on") or "on").strip().lower() not in ("off", "0", "false", "no")


def to_tw(text: str) -> str:
    try:
        import zhconv

        return zhconv.convert(text, "zh-tw")
    except Exception:
        return text


# ------------------------------------------------------------------------------
# Date parsing & strict freshness filter (past 7 days)
# ------------------------------------------------------------------------------
def parse_pub_timestamp(raw: str) -> int:
    """Parse RSS RFC-2822 pubDate or Atom ISO-8601 timestamp into UTC epoch seconds (0 if unknown)."""
    s = (raw or "").strip()
    if not s:
        return 0
    try:
        d = email.utils.parsedate_to_datetime(s)
        if d.tzinfo is None:
            d = d.replace(tzinfo=dt.timezone.utc)
        return int(d.timestamp())
    except Exception:
        pass
    try:
        iso = s.replace("Z", "+00:00")
        d = dt.datetime.fromisoformat(iso)
        if d.tzinfo is None:
            d = d.replace(tzinfo=dt.timezone.utc)
        return int(d.timestamp())
    except Exception:
        return 0


def format_pub_md(pub_ts: int) -> str:
    if not pub_ts:
        return ""
    try:
        return dt.datetime.fromtimestamp(pub_ts).strftime("%m/%d")
    except Exception:
        return ""


def age_days(pub_ts: int, now_ts: float | None = None) -> float | None:
    if not pub_ts:
        return None
    now = now_ts if now_ts is not None else time.time()
    return max(0.0, (now - pub_ts) / 86400.0)


def is_fresh(pub_ts: int, max_age_days: int = DEFAULT_MAX_AGE_DAYS, now_ts: float | None = None) -> bool:
    """Return True if timestamp is within `max_age_days` (or if feed had no timestamp)."""
    days = age_days(pub_ts, now_ts=now_ts)
    if days is None:
        return True
    return days <= max_age_days + 0.25


def recency_bonus(pub_ts: int, now_ts: float | None = None) -> int:
    days = age_days(pub_ts, now_ts=now_ts)
    if days is None:
        return 0
    if days <= 2.0:
        return 6
    if days <= 4.0:
        return 3
    if days <= 7.0:
        return 1
    return -10


# ------------------------------------------------------------------------------
# "/want <描述>": natural-language description -> search queries + strict relevance
# ------------------------------------------------------------------------------
WANT_FILLERS = [
    "我想要", "我想找", "我要", "想要", "想找", "希望", "幫我", "請", "找", "適合給", "適合", "最好是", "最好", "有沒有",
    "可以", "能夠", "一些", "關於", "類型的", "類型", "的題目", "題目", "的影片", "影片", "內容", "方面", "相關的", "相關",
    "之類的", "之類", "比較", "那種", "這種", "有", "能", "靠", "就能", "可以做",
]

# Broad brand/category words that alone should NOT make an unrelated article match `--want`
GENERIC_BRAND_TERMS = {
    "ai", "meta", "muse", "google", "gemini", "openai", "chatgpt", "claude", "anthropic", "apple",
    "microsoft", "copilot", "deepseek", "grok", "代理", "代理人", "agent", "工具", "模型", "新功能", "教學",
    "ai代理", "ai代理人", "ai工具", "ai助理", "ai模型", "meta ai", "meta muse", "個人ai", "個人ai代理",
}


def parse_want(desc: str) -> dict:
    tw = to_tw(desc.strip())
    chunks = []
    for raw in re.split(r"[，,、。；;！!？?\n]+|以及|還有|而且|並且|或是|或者", tw):
        c = raw
        for f in WANT_FILLERS:
            c = c.replace(f, " ")
        c = re.sub(r"(^|\s)的|的(\s|$)", " ", c)
        c = re.sub(r"\s+", " ", c).strip()
        if len(c.replace(" ", "")) >= 2:
            chunks.append(c)
    if not chunks:
        chunks = [tw[:30]]
    ai_chunks = [c for c in chunks if re.search(r"[A-Za-z]", c)]
    main = ai_chunks[0] if ai_chunks else max(chunks, key=len)
    others = [c for c in chunks if c != main]
    if not re.search(r"AI|人工智慧|模型|GPT|Gemini|Claude|DeepSeek|Muse", tw, re.I):
        main = f"AI {main}"

    # Build targeted queries combining brand + specific feature (avoid generic brand-only spam)
    queries = []
    if others:
        queries.append(f"{main} {others[0]}")
        if len(others) > 1:
            queries.append(f"{main} {others[1]}")
        queries.append(others[0])
    else:
        queries.append(main)

    terms: list[str] = []
    for t in extract_keywords(tw) + [w for c in chunks for w in re.split(r"[\s「」『』《》()（）]+", c)]:
        t = t.strip().lower()
        if len(t) >= 2 and t not in terms:
            terms.append(t)

    # Extract specific Chinese 2-char bigrams from non-brand parts so `--want` matches the actual topic!
    specific_terms = [t for t in terms if t not in GENERIC_BRAND_TERMS]
    brand_terms = [t for t in terms if t in GENERIC_BRAND_TERMS]
    compact = re.sub(r"[^\u4e00-\u9fffA-Za-z0-9]", "", " ".join(chunks).lower())
    bigrams = {
        compact[i : i + 2]
        for i in range(len(compact) - 1)
        if re.search(r"[\u4e00-\u9fff]", compact[i : i + 2])
    }
    # Remove overly generic bigrams like "代理" when specific terms exist
    specific_bigrams = {b for b in bigrams if b not in {"代理", "人工", "智慧", "功能", "工具", "使用", "什麼"}}

    return {
        "desc": tw,
        "chunks": chunks,
        "queries": list(dict.fromkeys(queries))[:3],
        "terms": terms,
        "specific_terms": specific_terms,
        "brand_terms": brand_terms,
        "bigrams": specific_bigrams or bigrams,
    }


def want_relevance(title: str, want: dict) -> tuple[int, list[str]]:
    t = to_tw(title).lower()
    spec_matched = [w for w in want["specific_terms"] if w in t]
    brand_matched = [w for w in want["brand_terms"] if w in t]
    compact = re.sub(r"[^\u4e00-\u9fffa-z0-9]", "", t)
    title_bi = {compact[i : i + 2] for i in range(len(compact) - 1)}
    overlap = sorted(want["bigrams"] & title_bi)

    # If the user asked for a specific feature/topic (not just a brand name),
    # reject generic brand articles that don't actually match the requested topic!
    if want["specific_terms"] and not spec_matched and len(overlap) < 2:
        return 0, []

    score = 5 * len(spec_matched) + 2 * len(brand_matched) + 2 * len(overlap)
    why = (spec_matched + brand_matched + overlap)[:4]
    # Deduplicate why preserving order
    why = list(dict.fromkeys(why))[:4]
    return score, why


# ------------------------------------------------------------------------------
# Sources: Taiwan & Global Tech Media + HN Trending + Bilibili + YouTube (7d)
# ------------------------------------------------------------------------------
def google_news_url(query: str, days: int = DEFAULT_MAX_AGE_DAYS) -> str:
    q = urllib.parse.quote(f"{query} when:{days}d")
    return f"https://news.google.com/rss/search?q={q}&hl=zh-TW&gl=TW&ceid=TW:zh-Hant"


AI_FILTER_RE = re.compile(
    r"AI|人工智慧|OpenAI|GPT|ChatGPT|Gemini|Claude|Anthropic|Meta\s*AI|Muse|DeepSeek|Grok|Perplexity|"
    r"NotebookLM|Sora|Veo|Kling|Runway|Cursor|Copilot|LLM|模型|代理|Agent|MCP|生成式|晶片|算力",
    re.I,
)

RSS_SOURCES = [
    ("TechNews 科技新報", "https://technews.tw/category/ai/feed/", False),
    ("電腦王阿達", "https://www.koc.com.tw/feed", True),
    ("T客邦", "https://www.techbang.com/posts.rss", True),
    ("iThome", "https://www.ithome.com.tw/rss", True),
    ("INSIDE 硬塞", "https://www.inside.com.tw/feed/rss", True),
    ("TechCrunch", "https://techcrunch.com/category/artificial-intelligence/feed/", False),
    ("The Verge", "https://www.theverge.com/rss/ai-artificial-intelligence/index.xml", False),
    (
        "台灣AI新聞",
        google_news_url("AI 新功能 OR OpenAI OR Gemini OR Claude OR DeepSeek OR AI 工具", days=DEFAULT_MAX_AGE_DAYS),
        False,
    ),
]


def _extract_publisher_and_title(raw_title: str, feed_name: str, source_el: ET.Element | None) -> tuple[str, str]:
    """Strip trailing ' - Publisher' from titles and resolve the real media publisher name."""
    pub = (source_el.text or "").strip() if source_el is not None and source_el.text else ""
    clean_title = raw_title.strip()
    m = re.search(r"\s+[-－—|｜]\s+([^-－—|｜]{2,28})$", clean_title)
    if m:
        tail = m.group(1).strip()
        if not pub:
            pub = tail
        clean_title = clean_title[: m.start()].strip()

    # Never label an item "Google News" — prefer real publisher, else clean feed name
    if pub and pub.lower() != "google news":
        real_source = pub
    elif "google news" in feed_name.lower() or feed_name == "台灣AI新聞":
        real_source = "科技新聞"
    else:
        real_source = feed_name
    return clean_title, real_source


def fetch_feed(
    name: str,
    url: str,
    require_ai_filter: bool = False,
    max_age_days: int = DEFAULT_MAX_AGE_DAYS,
) -> list[dict]:
    req = urllib.request.Request(
        url,
        headers={"User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AI-Video-Studio/2.0"},
    )
    items: list[dict] = []
    now_ts = time.time()
    try:
        with urllib.request.urlopen(req, timeout=14) as resp:
            raw = resp.read()
        root = ET.fromstring(raw)
        entries = root.findall(".//item") or root.findall(".//{http://www.w3.org/2005/Atom}entry")
        for el in entries[:25]:
            title_el = el.find("title")
            if title_el is None:
                title_el = el.find("{http://www.w3.org/2005/Atom}title")
            link_el = el.find("link")
            if link_el is None:
                link_el = el.find("{http://www.w3.org/2005/Atom}link")
            pub_el = el.find("pubDate")
            if pub_el is None:
                pub_el = el.find("{http://www.w3.org/2005/Atom}published")
            if pub_el is None:
                pub_el = el.find("{http://www.w3.org/2005/Atom}updated")
            source_el = el.find("source")

            raw_title = html.unescape((title_el.text or "").strip()) if title_el is not None else ""
            if not raw_title:
                continue

            pub_ts = parse_pub_timestamp(pub_el.text if pub_el is not None else "")
            if not is_fresh(pub_ts, max_age_days=max_age_days, now_ts=now_ts):
                continue

            clean_title, real_source = _extract_publisher_and_title(raw_title, name, source_el)
            if not clean_title:
                continue

            if require_ai_filter and not AI_FILTER_RE.search(clean_title):
                continue

            link = ""
            if link_el is not None:
                link = (link_el.text or "").strip() or link_el.attrib.get("href", "").strip()

            md = format_pub_md(pub_ts)
            source_note = f"{real_source} · {md}" if md else real_source
            items.append({
                "title": clean_title,
                "url": link,
                "source": real_source,
                "source_note": source_note,
                "pub_ts": pub_ts,
                "pub_date": md,
            })
    except Exception as exc:
        print(f"⚠️ 抓取 {name} 失敗（已略過）：{exc}")
    return items


def fetch_hackernews_ai(days: int = DEFAULT_MAX_AGE_DAYS, limit: int = 10) -> list[dict]:
    """Fetch genuinely upvoted AI discussions from Hacker News in the past `days` days."""
    since = int(time.time() - days * 86400)
    qs = urllib.parse.urlencode({
        "query": "AI OR OpenAI OR Gemini OR Claude OR DeepSeek OR LLM",
        "tags": "story",
        "numericFilters": f"created_at_i>{since},points>100",
        "hitsPerPage": str(limit),
    })
    url = f"https://hn.algolia.com/api/v1/search?{qs}"
    req = urllib.request.Request(url, headers={"User-Agent": "AI-Video-Studio/2.0"})
    out: list[dict] = []
    try:
        with urllib.request.urlopen(req, timeout=12) as resp:
            data = json.loads(resp.read().decode("utf-8"))
        for hit in data.get("hits", []):
            title = html.unescape((hit.get("title") or "").strip())
            if not title or not AI_FILTER_RE.search(title):
                continue
            pts = int(hit.get("points") or 0)
            pub_ts = int(hit.get("created_at_i") or 0)
            link = (hit.get("url") or "").strip() or f"https://news.ycombinator.com/item?id={hit.get('objectID', '')}"
            md = format_pub_md(pub_ts)
            out.append({
                "title": title,
                "url": link,
                "source": "Hacker News",
                "source_note": f"Hacker News 🔥{pts}票" + (f" · {md}" if md else ""),
                "pub_ts": pub_ts,
                "pub_date": md,
                "hn_points": pts,
            })
    except Exception as exc:
        print(f"⚠️ 抓取 Hacker News 失敗（已略過）：{exc}")
    return out


def youtube_search(query: str, days: int = DEFAULT_MAX_AGE_DAYS, limit: int = 8) -> list[dict]:
    """Recent popular YouTube videos from the past `days` days (titles & views only, as a topic signal)."""
    try:
        from googleapiclient.discovery import build
        from upload_gdrive_helper import get_google_creds

        creds = get_google_creds(load_env_local(), "youtube", open_browser=False)
        yt = build("youtube", "v3", credentials=creds, cache_discovery=False)
        after = (dt.datetime.utcnow() - dt.timedelta(days=days)).strftime("%Y-%m-%dT%H:%M:%SZ")
        res = yt.search().list(
            part="snippet", q=query, type="video", order="viewCount", maxResults=limit,
            regionCode="TW", relevanceLanguage="zh-Hant", publishedAfter=after,
        ).execute()
        ids = [i["id"]["videoId"] for i in res.get("items", [])]
        views = {}
        if ids:
            st = yt.videos().list(part="statistics", id=",".join(ids)).execute()
            views = {v["id"]: int(v.get("statistics", {}).get("viewCount", 0)) for v in st.get("items", [])}
        out = []
        for i in res.get("items", []):
            vid = i["id"]["videoId"]
            v = views.get(vid, 0)
            pub_ts = parse_pub_timestamp(i["snippet"].get("publishedAt", ""))
            md = format_pub_md(pub_ts)
            out.append({
                "title": html.unescape(i["snippet"]["title"]),
                "url": f"https://youtu.be/{vid}",
                "source": "YouTube 熱門",
                "views": v,
                "pub_ts": pub_ts,
                "pub_date": md,
                "source_note": f"YouTube 觀看 {bilibili_source.format_views(v)}" + (f" · {md}" if md else ""),
                "inspiration_only": True,
            })
        return out
    except Exception as exc:
        print(f"⚠️ YouTube 搜尋失敗（已略過）：{str(exc)[:160]}")
        return []


# ------------------------------------------------------------------------------
# Tool / Brand detection (earliest mention wins!) & non-repeating angles
# ------------------------------------------------------------------------------
_EN_BOUND_L = r"(?<![A-Za-z0-9])"
_EN_BOUND_R = r"(?![A-Za-z0-9])"

TOOL_NAME_PATTERNS = [
    rf"{_EN_BOUND_L}Muse\s+(?:Video|Image|Spaces?)\s*\d*(?:\.\d+)?{_EN_BOUND_R}",
    rf"{_EN_BOUND_L}Meta\s+Muse{_EN_BOUND_R}",
    rf"{_EN_BOUND_L}Meta\s+AI{_EN_BOUND_R}",
    rf"{_EN_BOUND_L}OpenAI\s+[A-Z][A-Za-z0-9.\-]{{1,20}}{_EN_BOUND_R}",
    rf"{_EN_BOUND_L}GPT[-\s]?\d+(?:\.\d+)?(?:\s+[A-Za-z0-9\-]+)?{_EN_BOUND_R}",
    rf"{_EN_BOUND_L}ChatGPT(?:\s+[A-Za-z0-9]+)?{_EN_BOUND_R}",
    rf"{_EN_BOUND_L}Google\s+AI\s+(?:Plus|Pro|Studio|Ultra){_EN_BOUND_R}",
    rf"{_EN_BOUND_L}Gemini\s+(?:Live|Agent|\d+(?:\.\d+)?(?:\s+(?:Pro|Flash|Ultra|Neon))?){_EN_BOUND_R}",
    rf"{_EN_BOUND_L}Gemini{_EN_BOUND_R}",
    rf"{_EN_BOUND_L}NotebookLM{_EN_BOUND_R}",
    rf"{_EN_BOUND_L}Claude\s+(?:Code|Cowork|Duet|Opus|Sonnet|Haiku|\d+(?:\.\d+)?){_EN_BOUND_R}",
    rf"{_EN_BOUND_L}Claude{_EN_BOUND_R}",
    rf"{_EN_BOUND_L}Google\s+Antigravity{_EN_BOUND_R}",
    rf"{_EN_BOUND_L}Grok\s+Bot{_EN_BOUND_R}",
    rf"{_EN_BOUND_L}Photoshop{_EN_BOUND_R}",
    rf"{_EN_BOUND_L}Lightroom{_EN_BOUND_R}",
    rf"{_EN_BOUND_L}Adobe(?:\s+Firefly)?{_EN_BOUND_R}",
    rf"{_EN_BOUND_L}AIFreeForever{_EN_BOUND_R}",
    rf"{_EN_BOUND_L}Perplexity(?:\s+[A-Za-z0-9]+)?{_EN_BOUND_R}",
    rf"{_EN_BOUND_L}Sora\s*\d*(?:\.\d+)?{_EN_BOUND_R}",
    rf"{_EN_BOUND_L}Veo\s*\d*(?:\.\d+)?{_EN_BOUND_R}",
    rf"{_EN_BOUND_L}Kling\s*\d*(?:\.\d+)?{_EN_BOUND_R}",
    rf"{_EN_BOUND_L}Runway(?:\s+Gen[-\s]?\d+)?{_EN_BOUND_R}",
    rf"{_EN_BOUND_L}Cursor{_EN_BOUND_R}",
    rf"{_EN_BOUND_L}Copilot{_EN_BOUND_R}",
    rf"{_EN_BOUND_L}Apple\s+Intelligence{_EN_BOUND_R}",
    rf"{_EN_BOUND_L}DeepSeek(?:[-\s][A-Za-z0-9.]+)?{_EN_BOUND_R}",
    rf"{_EN_BOUND_L}Qwen(?:\s*\d+(?:\.\d+)?)?{_EN_BOUND_R}",
    rf"{_EN_BOUND_L}Grok(?:\s*\d+(?:\.\d+)?)?{_EN_BOUND_R}",
    rf"{_EN_BOUND_L}Midjourney(?:\s*v?\d+(?:\.\d+)?)?{_EN_BOUND_R}",
    rf"{_EN_BOUND_L}Canva\s*AI{_EN_BOUND_R}",
    rf"{_EN_BOUND_L}Notion\s*AI{_EN_BOUND_R}",
    rf"{_EN_BOUND_L}Muse{_EN_BOUND_R}",
    rf"{_EN_BOUND_L}OpenAI{_EN_BOUND_R}",
    rf"{_EN_BOUND_L}Anthropic{_EN_BOUND_R}",
    rf"{_EN_BOUND_L}Google{_EN_BOUND_R}",
    rf"{_EN_BOUND_L}NVIDIA{_EN_BOUND_R}",
    rf"{_EN_BOUND_L}Meta{_EN_BOUND_R}",
]

# Normalize tool names into brand buckets so Daily Top-5 never repeats the same brand 3 times
BRAND_BUCKETS = [
    ("meta-muse", r"meta\s*muse|\bmuse\b|meta\s*ai|meta"),
    ("google-gemini", r"gemini|notebooklm|veo|google\s*ai|google"),
    ("openai-chatgpt", r"openai|chatgpt|gpt[-\s]?\d|sora"),
    ("anthropic-claude", r"claude|anthropic"),
    ("deepseek", r"deepseek"),
    ("apple", r"apple\s*intelligence|apple|siri|iphone"),
    ("xai-grok", r"\bgrok\b|xai"),
    ("perplexity", r"perplexity"),
    ("microsoft", r"copilot|microsoft"),
    ("cursor", r"cursor"),
    ("nvidia", r"nvidia|輝達"),
    ("qwen", r"qwen|通義|千問"),
]


GENERIC_COMPANY_NAMES = {"google", "meta", "openai", "anthropic", "microsoft", "nvidia", "apple"}


def extract_tool_name(title: str) -> str:
    """Extract the primary AI tool/product name appearing FIRST in the headline.
    Prefers specific product names (e.g. Gemini, Claude Code, ChatGPT, Meta Muse) over bare company names."""
    specific: list[tuple[int, int, str]] = []
    generic: list[tuple[int, int, str]] = []
    for pat in TOOL_NAME_PATTERNS:
        m = re.search(pat, title, re.I)
        if m:
            txt = re.sub(r"\s+", " ", m.group(0)).strip()
            entry = (m.start(), -len(txt), txt)
            if txt.lower() in GENERIC_COMPANY_NAMES:
                generic.append(entry)
            else:
                specific.append(entry)
    pool = specific or generic
    if not pool:
        return "AI 工具"
    pool.sort()
    return pool[0][2]


def extract_brand_bucket(title: str) -> str:
    tool = extract_tool_name(title)
    for bucket, pat in BRAND_BUCKETS:
        if re.search(pat, tool, re.I):
            return bucket
    for bucket, pat in BRAND_BUCKETS:
        if re.search(pat, title, re.I):
            return bucket
    return f"other:{norm_title(title)[:6]}"


# Context-aware, varied video angles — NO forced "開關" spam!
# Tuple: (category_id, regex, template)
TOPIC_ANGLE_RULES = [
    (
        "vibe-app",
        r"生成.*應用|應用程式|專屬應用|靠對話.*做|vibe\s*cod|スペース|spaces|寫程式|claude\s*code|cursor|做\s*app|開發工具",
        "{tool} 實戰：免寫程式一句話生成專屬 App，新手上手教學",
    ),
    (
        "versus",
        r"迎戰|對決|比較|vs\.?|大戰|超車|pk|誰更強|完勝",
        "{tool} 正面評比：跟對手差在哪？免費額度與挑選建議",
    ),
    (
        "video-gen",
        r"影片|視頻|video|sora|veo|kling|runway|短片|剪輯|生影|muse\s*video",
        "{tool} AI 影片實測：免費生成步驟、畫質效果與實戰技巧",
    ),
    (
        "image-gen",
        r"生圖|繪圖|修圖|海報|插畫|image|midjourney|canva|photo|設計",
        "{tool} 繪圖／修圖實戰：高質感提示詞與免費額度整理",
    ),
    (
        "free-deal",
        r"免費|free|學生|優惠|領取|代幣|額度|0\s*元|限時",
        "{tool} 免費額度怎麼領？申請步驟實測與省錢攻略",
    ),
    (
        "voice-learn",
        r"語音|聲音|voice|live|翻譯|podcast|notebooklm|學習|筆記|讀書",
        "{tool} 語音與學習神技巧：日常效率翻倍的 3 個用法",
    ),
    (
        "hardware",
        r"手機|iphone|android|眼鏡|穿戴|硬體|機器人|晶片|汽車|siri|apple\s*intelligence",
        "{tool} 硬體與生活亮點：一般人最有感的 3 大升級",
    ),
    (
        "security",
        r"外洩|漏洞|cve|盜刷|詐騙|駭客|資安爭議|隱私爭議|leak|breach|scam|資安危機",
        "{tool} 資安爭議解析：一般人會受什麼影響＋必做自保步驟",
    ),
    (
        "agent-workflow",
        r"agent|代理|代理人|自動化|操控|瀏覽器|mcp|workflow|工作流|代打電話",
        "{tool} 實測攻略：3 個真實省時場景＋新手避坑指南",
    ),
    (
        "launch",
        r"發布|發表|推出|上線|開放|新版|升級|新功能|release|launch|announce|open[\s-]?source|開源",
        "{tool} 新功能開箱實測：跟舊版差在哪？最值得試的 3 招",
    ),
]

FALLBACK_ANGLES = [
    "{tool} 最新亮點白話解析：一般人怎麼用最省時間",
    "{tool} 實測教學：3 個馬上能上手的工作與生活情境",
    "{tool} 功能全解析：優缺點、費用方案與替代工具比較",
    "{tool} 新手入門懶人包：10 分鐘從零上手核心玩法",
    "{tool} 趨勢解讀：為什麼這週爆紅？實際試用給你看",
]


def suggest_angle(title: str, idx: int, used_categories: set[str] | None = None) -> str:
    """Build a specific, non-repeating YouTube video angle matched to the actual news topic."""
    tool = extract_tool_name(title)
    used = used_categories if used_categories is not None else set()
    for cat, pattern, template in TOPIC_ANGLE_RULES:
        if cat in used:
            continue
        if re.search(pattern, title, re.I):
            used.add(cat)
            return template.format(tool=tool)
    # Pick an unused fallback template so no two cards read identically
    for offset in range(len(FALLBACK_ANGLES)):
        slot = (idx + offset) % len(FALLBACK_ANGLES)
        cat = f"fallback-{slot}"
        if cat not in used:
            used.add(cat)
            return FALLBACK_ANGLES[slot].format(tool=tool)
    return FALLBACK_ANGLES[idx % len(FALLBACK_ANGLES)].format(tool=tool)


# ------------------------------------------------------------------------------
# Scoring, multi-source heat clustering & already-produced episode awareness
# ------------------------------------------------------------------------------
HIGH_SIGNAL_KEYWORDS = [
    ("免費", 3), ("free", 2), ("上線", 3), ("開放", 3), ("推出", 2), ("新功能", 4), ("開源", 3),
    ("教學", 2), ("實測", 3), ("生成", 2), ("應用程式", 3), ("對決", 3), ("迎戰", 2),
    ("agent", 2), ("代理", 2), ("助理", 2), ("小幫手", 2),
    ("openai", 2), ("chatgpt", 2), ("gemini", 2), ("claude", 2), ("deepseek", 3), ("grok", 2),
    ("apple", 2), ("perplexity", 2), ("notebooklm", 3), ("qwen", 2),
    ("sora", 3), ("veo", 3), ("cursor", 3), ("mcp", 2), ("影片", 2), ("語音", 2), ("瀏覽器", 2),
]

BAD_TOPIC_KEYWORDS = (
    "財報", "股價", "市值", "收購傳聞", "美股", "台股", "概念股", "股評", "漲停", "目標價",
    "earnings", "lawsuit", "ipo", "stock", "shares", "valuation", "quarterly results",
)


def load_recent_episode_brands() -> set[str]:
    """Scan existing episodes so Daily Top-5 mildly de-prioritizes repeating topics we just covered."""
    covered: set[str] = set()
    ep_root = PROJECT_ROOT / "episodes"
    if not ep_root.exists():
        return covered
    for ep_file in ep_root.glob("*/episode.json"):
        try:
            data = json.loads(ep_file.read_text(encoding="utf-8"))
            title = data.get("title", "")
            if title:
                covered.add(extract_brand_bucket(title))
        except Exception:
            continue
    return covered


def title_tokens_for_cluster(title: str) -> set[str]:
    t = to_tw(title).lower()
    en = set(re.findall(r"[a-z][a-z0-9.]{2,}", t))
    zh_only = re.sub(r"[^\u4e00-\u9fff]", "", t)
    zh_bi = {zh_only[i : i + 2] for i in range(len(zh_only) - 1)}
    return en | zh_bi


def is_same_story(tokens_a: set[str], tokens_b: set[str]) -> bool:
    if not tokens_a or not tokens_b:
        return False
    inter = len(tokens_a & tokens_b)
    smaller = min(len(tokens_a), len(tokens_b))
    return inter >= 4 and (inter / max(1, smaller)) >= 0.42


def score_topic(item: dict, prefs: dict | None = None, covered_brands: set[str] | None = None) -> int:
    t = item["title"].lower()
    score = preference_score(item["title"], prefs) if prefs else 0
    score += recency_bonus(int(item.get("pub_ts", 0) or 0))
    score += bilibili_source.popularity_bonus(int(item.get("views", 0) or 0))

    hn_pts = int(item.get("hn_points", 0) or 0)
    if hn_pts >= 400:
        score += 7
    elif hn_pts >= 200:
        score += 4
    elif hn_pts >= 100:
        score += 2

    # Prefer Traditional Chinese titles slightly for Taiwan mass audience
    if re.search(r"[\u4e00-\u9fff]", item["title"]):
        score += 4

    for kw, pts in HIGH_SIGNAL_KEYWORDS:
        if kw in t:
            score += pts

    for bad in BAD_TOPIC_KEYWORDS:
        if bad in t:
            score -= 6

    # Mildly de-prioritize brands we just covered in an existing episode (unless it's a big fresh feature)
    if covered_brands and extract_brand_bucket(item["title"]) in covered_brands:
        if not re.search(r"新功能|新版|發布|推出|スペース|spaces|v\d|\d+\.\d", t, re.I):
            score -= 4

    return score


def query_terms(query: str) -> list[str]:
    return [x for x in re.split(r"[\s,，、]+", (query or "").lower()) if x]


def cluster_and_dedupe(items: list[dict], pinned_norms: set[str], prefs: dict) -> list[dict]:
    """Deduplicate identical & same-event articles; reward multi-outlet trending stories with a heat bonus."""
    clusters: list[dict] = []  # {"rep": item, "tokens": set, "sources": set}
    seen_norms = set(pinned_norms)

    for item in items:
        norm = norm_title(item["title"])
        if norm in seen_norms or len(norm) < 4 or is_rejected(item["title"], prefs):
            continue
        seen_norms.add(norm)
        toks = title_tokens_for_cluster(item["title"])

        merged = False
        for cl in clusters:
            if is_same_story(toks, cl["tokens"]):
                cl["sources"].add(item.get("source", ""))
                # Prefer the higher-scoring or fresher Traditional Chinese headline as representative
                if item.get("score", 0) > cl["rep"].get("score", 0):
                    cl["rep"] = item
                cl["tokens"] |= toks
                merged = True
                break
        if not merged:
            clusters.append({
                "rep": item,
                "tokens": set(toks),
                "sources": {item.get("source", "")},
            })

    out: list[dict] = []
    for cl in clusters:
        rep = cl["rep"]
        outlet_count = len([s for s in cl["sources"] if s])
        if outlet_count > 1:
            heat = min(9, (outlet_count - 1) * 3)
            rep["score"] = rep.get("score", 0) + heat
            rep["heat_outlets"] = outlet_count
            note = rep.get("source_note") or rep.get("source", "")
            if "家媒體熱議" not in note:
                rep["source_note"] = f"{note} · 🔥{outlet_count}家熱議"
        out.append(rep)
    return out


def pick_top5(query: str = "", want_desc: str = "") -> list[dict]:
    prefs = load_prefs()
    covered_brands = load_recent_episode_brands()
    pool: list[dict] = []
    want = parse_want(want_desc) if want_desc else None
    use_bili = bilibili_enabled()

    if want:
        # Strict 7-day freshness first; only expand to 14 days if fewer than 3 relevant hits found
        for days_window in (DEFAULT_MAX_AGE_DAYS, 14):
            temp_pool: list[dict] = []
            for q in want["queries"]:
                temp_pool.extend(fetch_feed(q, google_news_url(q, days=days_window), max_age_days=days_window))
            for name, url, need_ai in RSS_SOURCES[:-1]:
                temp_pool.extend(fetch_feed(name, url, require_ai_filter=need_ai, max_age_days=days_window))
            if use_bili:
                for b in bilibili_source.search(want["queries"][0], days=days_window, limit=6):
                    b["pub_ts"] = int(b.get("pubdate") or 0)
                    b["pub_date"] = format_pub_md(b["pub_ts"])
                    temp_pool.append(b)
            temp_pool.extend(youtube_search(want["queries"][0], days=days_window, limit=6))

            hits = [x for x in temp_pool if want_relevance(x["title"], want)[0] > 0]
            pool = hits
            if len(hits) >= 3 or days_window == 14:
                break
    elif query:
        pool.extend(fetch_feed(query, google_news_url(query, days=DEFAULT_MAX_AGE_DAYS), max_age_days=DEFAULT_MAX_AGE_DAYS))
        pool.extend(fetch_feed(f"{query} AI", google_news_url(f"{query} AI", days=DEFAULT_MAX_AGE_DAYS), max_age_days=DEFAULT_MAX_AGE_DAYS))
        terms = query_terms(query)
        for name, url, need_ai in RSS_SOURCES[:-1]:
            pool.extend(
                x for x in fetch_feed(name, url, require_ai_filter=need_ai, max_age_days=DEFAULT_MAX_AGE_DAYS)
                if any(tm in x["title"].lower() for tm in terms)
            )
        if use_bili:
            for b in bilibili_source.search(query, days=DEFAULT_MAX_AGE_DAYS, limit=6):
                b["pub_ts"] = int(b.get("pubdate") or 0)
                pool.append(b)
    else:
        for name, url, need_ai in RSS_SOURCES:
            pool.extend(fetch_feed(name, url, require_ai_filter=need_ai, max_age_days=DEFAULT_MAX_AGE_DAYS))
        pool.extend(fetch_hackernews_ai(days=DEFAULT_MAX_AGE_DAYS, limit=10))
        # Standing focus directions set via /focus are also scoped to past 7 days
        for f in prefs.get("focus", [])[:3]:
            pool.extend(fetch_feed(f, google_news_url(f, days=DEFAULT_MAX_AGE_DAYS), max_age_days=DEFAULT_MAX_AGE_DAYS))
        if use_bili:
            for b in bilibili_source.fetch_popular_ai(limit=8):
                b["pub_ts"] = int(b.get("pubdate") or 0)
                if is_fresh(b["pub_ts"], max_age_days=DEFAULT_MAX_AGE_DAYS):
                    pool.append(b)
            for b in bilibili_source.search("AI 新功能", days=DEFAULT_MAX_AGE_DAYS, limit=6):
                b["pub_ts"] = int(b.get("pubdate") or 0)
                if is_fresh(b["pub_ts"], max_age_days=DEFAULT_MAX_AGE_DAYS):
                    pool.append(b)

    pinned: list[dict] = []
    if not query and not want_desc:
        pinned = load_pinned_topics(active_only=True, prefs=prefs)[:5]
    pinned_norms = {norm_title(p["title"]) for p in pinned if p.get("title")}

    scored: list[dict] = []
    for item in pool:
        item["score"] = score_topic(item, prefs, covered_brands=None if (query or want) else covered_brands)
        if want:
            rel, why = want_relevance(item["title"], want)
            if rel <= 0:
                continue
            item["score"] += rel * 3
            item["why"] = why
        scored.append(item)

    unique = cluster_and_dedupe(scored, pinned_norms, prefs)
    unique.sort(key=lambda x: (x["score"], x.get("pub_ts", 0)), reverse=True)

    if query or want:
        selected = unique[:5]
    else:
        # Enforce strict brand/topic diversity: max 1 item per primary AI brand across the 5 daily picks!
        remaining = max(0, 5 - len(pinned))
        used_brands: set[str] = {extract_brand_bucket(p["title"]) for p in pinned if p.get("title")}

        def pick_diverse(candidates: list[dict], limit: int) -> list[dict]:
            picked: list[dict] = []
            for cand in candidates:
                if len(picked) >= limit:
                    break
                b = extract_brand_bucket(cand["title"])
                if b in used_brands:
                    continue
                used_brands.add(b)
                picked.append(cand)
            return picked

        bili = [x for x in unique if x.get("source") == bilibili_source.SOURCE_NAME]
        news = [x for x in unique if x not in bili]
        zh = [x for x in news if re.search(r"[\u4e00-\u9fff]", x["title"])]
        en = [x for x in news if not re.search(r"[\u4e00-\u9fff]", x["title"])]

        fill_pool: list[dict] = []
        fill_pool.extend(pick_diverse(zh, 3 if bili else 4))
        if bili:
            fill_pool.extend(pick_diverse(bili, 1))
        fill_pool.extend(pick_diverse(en, 1))
        if len(fill_pool) < remaining:
            fill_pool.extend(pick_diverse(unique, remaining - len(fill_pool)))
        # Final fallback if fewer than 5 distinct brands existed this week
        if len(fill_pool) < remaining:
            for x in unique:
                if x not in fill_pool:
                    fill_pool.append(x)
                if len(fill_pool) >= remaining:
                    break

        selected = list(pinned) + fill_pool[:remaining]

    top5 = selected[:5]
    used_angle_cats: set[str] = set()
    for idx, t in enumerate(top5):
        clean_title = t["title"].strip()
        t["title"] = clean_title
        if not t.get("angle"):
            t["angle"] = suggest_angle(clean_title, idx, used_categories=used_angle_cats)
        t["keywords"] = extract_keywords(clean_title)
    return top5


def send_topics_card(env: dict[str, str], topics: list[dict], query: str = "", want_desc: str = "") -> str:
    token = require_env(env, "TELEGRAM_BOT_TOKEN")
    chat_id = require_env(env, "TELEGRAM_ALLOWED_CHAT_ID")

    batch_id = hashlib.sha1(f"topics-{time.time()}".encode()).hexdigest()[:8]
    batches = {}
    if TOPIC_BATCHES_FILE.exists():
        try:
            batches = json.loads(TOPIC_BATCHES_FILE.read_text(encoding="utf-8"))
        except Exception:
            batches = {}
    batches[batch_id] = {
        "created_at": dt.datetime.now().isoformat(timespec="seconds"),
        "query": query,
        "want": to_tw(want_desc),
        "topics": topics,
    }
    if len(batches) > 20:
        for k in list(batches.keys())[:-20]:
            batches.pop(k, None)
    TOPIC_BATCHES_FILE.parent.mkdir(parents=True, exist_ok=True)
    TOPIC_BATCHES_FILE.write_text(json.dumps(batches, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    today = dt.datetime.now().strftime("%Y/%m/%d")
    nums = ["1️⃣", "2️⃣", "3️⃣", "4️⃣", "5️⃣"]
    if want_desc:
        header = f"🎯 <b>近 7 天相關熱門題目（{today}）</b>\n「{html.escape(to_tw(want_desc))}」"
    elif query:
        header = f"🔎 <b>近 7 天指定搜尋：{html.escape(query)}（{today}）</b>"
    else:
        header = f"🔥 <b>本週近 7 天 AI 熱門選題 Top 5（{today}）</b>"
    lines = [
        header,
        "每題都可以：<b>選這題</b>（鎖定開工）／👍 符合／👎 不符合（之後不再出現）／✏️ 提建議\n",
    ]
    if not topics:
        lines.append("（近 7 天沒有找到高度相關的新話題，可以換個關鍵字或按「🔄 重新抓一批」看本週全網熱門）\n")
    buttons = []
    for i, t in enumerate(topics):
        safe_title = html.escape(t["title"])
        safe_angle = html.escape(t["angle"])
        url = t.get("url", "")
        link_html = f' <a href="{html.escape(url)}">[原文]</a>' if url else ""
        src_line = html.escape(t.get("source_note") or t["source"])
        icon = "📌" if t.get("pinned_id") else ("📺" if t.get("inspiration_only") else "📰")
        why = f"\n    ✅ 符合：{html.escape('、'.join(t['why']))}" if t.get("why") else ""
        lines.append(f"{nums[i]} <b>{safe_title}</b>{link_html}\n    {icon} {src_line} · 💡 {safe_angle}{why}\n")
        buttons.append(
            [
                {"text": f"{nums[i]} 選這題", "callback_data": f"topic:{batch_id}:{i}"},
                {"text": "👍 符合", "callback_data": f"tfb:{batch_id}:{i}:up"},
                {"text": "👎 不符合", "callback_data": f"tfb:{batch_id}:{i}:down"},
                {"text": "✏️ 建議", "callback_data": f"tsg:{batch_id}:{i}"},
            ]
        )

    buttons.append(
        [
            {"text": "🔎 指定搜尋方向", "callback_data": f"tsr:{batch_id}"},
            {"text": "🔄 重新抓一批", "callback_data": f"topic:{batch_id}:refresh"},
        ]
    )
    buttons.append(
        [
            {"text": "🎯 描述想要的題目", "callback_data": f"tsw:{batch_id}"},
            {"text": "⚙️ 我的選題偏好", "callback_data": f"tpf:{batch_id}"},
        ]
    )
    if any(t.get("inspiration_only") for t in topics):
        lines.append("📺＝B站／YouTube 熱門影片，只當「題目靈感」；選了會重新查一手資料原創製作，不使用原影片內容。")

    payload = {
        "chat_id": chat_id,
        "text": "\n".join(lines),
        "parse_mode": "HTML",
        "disable_web_page_preview": True,
        "reply_markup": {"inline_keyboard": buttons},
    }
    url = f"https://api.telegram.org/bot{token}/sendMessage"
    req = urllib.request.Request(
        url,
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=30) as resp:
        res = json.loads(resp.read().decode("utf-8"))
    if not res.get("ok"):
        raise RuntimeError(f"Telegram sendMessage failed: {res}")
    kind = "近 7 天依描述找題目" if want_desc else ("近 7 天指定搜尋" if query else "本週近 7 天 5 大熱門 AI 話題")
    print(f"✅ 已推播{kind}至 Telegram（batch_id={batch_id}）")
    return batch_id


def main() -> None:
    parser = argparse.ArgumentParser(description="Daily Top-5 Hot AI Topics Scout (Past-7-Days Trending)")
    parser.add_argument("--send", action="store_true", help="Send Top-5 picker card to Telegram")
    parser.add_argument("--dry-run", action="store_true", help="Print Top-5 topics as JSON without sending")
    parser.add_argument("--query", default="", help="Custom search direction, e.g. \"Claude Code\"")
    parser.add_argument("--want", default="", help="Natural-language description of the topic you want")
    args = parser.parse_args()

    query = args.query.strip()[:80]
    want_desc = args.want.strip()[:300]
    topics = pick_top5(query, want_desc)
    if args.dry_run or not args.send:
        print(json.dumps(topics, ensure_ascii=False, indent=2))
    if args.send:
        env = load_env_local()
        send_topics_card(env, topics, query, want_desc)


if __name__ == "__main__":
    main()
