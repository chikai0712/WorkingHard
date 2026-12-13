#!/usr/bin/env python3
"""
Daily Top-5 Hot AI Topics Scout & Telegram Picker.

Fetches fresh AI news from high-signal Traditional Chinese & Global RSS feeds
(zero paid API cost), scores them for mass-audience 10-min YouTube tutorial appeal,
deduplicates, saves the batch in `.auth/topic-batches.json`, and sends an
interactive 5-button picker card straight to your Telegram!

Each topic row has: 選這題 / 👍 符合 / 👎 不符合 / ✏️ 建議, plus a 🔎 custom-search button.
Ranking learns from your 👍/👎 marks and standing /focus directions (see topic_prefs.py).

Usage:
  .venv/bin/python scripts/publish/daily-ai-topics.py --send
  .venv/bin/python scripts/publish/daily-ai-topics.py --send --query "Gemini 隱私設定"
  .venv/bin/python scripts/publish/daily-ai-topics.py --send --want "適合上班族、10 分鐘能學會的免費 AI 自動化工具，最好有台灣案例"
  .venv/bin/python scripts/publish/daily-ai-topics.py --dry-run

Sources: RSS news + Google News (+ /focus directions) + Bilibili popular/search as a topic radar
(titles & view counts only; BILIBILI_TOPICS=off disables) + YouTube search in --want mode.
"""
from __future__ import annotations

import argparse
import datetime as dt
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


def bilibili_enabled() -> bool:
    return (load_env_local().get("BILIBILI_TOPICS", "on") or "on").strip().lower() not in ("off", "0", "false", "no")


def to_tw(text: str) -> str:
    try:
        import zhconv

        return zhconv.convert(text, "zh-tw")
    except Exception:
        return text


# ------------------------------------------------------------------------------
# "/want <描述>": natural-language description -> search queries + relevance
# ------------------------------------------------------------------------------
WANT_FILLERS = [
    "我想要", "我想找", "我要", "想要", "想找", "希望", "幫我", "請", "找", "適合給", "適合", "最好是", "最好", "有沒有",
    "可以", "能夠", "一些", "關於", "類型的", "類型", "的題目", "題目", "的影片", "影片", "內容", "方面", "相關的", "相關",
    "之類的", "之類", "比較", "那種", "這種", "有", "能",
]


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
    if not re.search(r"AI|人工智慧|模型|GPT|Gemini|Claude", tw, re.I):
        main = f"AI {main}"
    queries = [main] + [f"{main} {c}" for c in others[:2]]
    terms: list[str] = []
    for t in extract_keywords(tw) + [w for c in chunks for w in c.split(" ")]:
        t = t.strip().lower()
        if len(t) >= 2 and t not in terms:
            terms.append(t)
    compact = re.sub(r"[^\u4e00-\u9fffA-Za-z0-9]", "", " ".join(chunks).lower())
    bigrams = {compact[i:i + 2] for i in range(len(compact) - 1) if re.search(r"[\u4e00-\u9fff]", compact[i:i + 2])}
    return {"desc": tw, "chunks": chunks, "queries": list(dict.fromkeys(queries))[:3], "terms": terms, "bigrams": bigrams}


def want_relevance(title: str, want: dict) -> tuple[int, list[str]]:
    t = to_tw(title).lower()
    matched = [w for w in want["terms"] if w in t]
    compact = re.sub(r"[^\u4e00-\u9fffa-z0-9]", "", t)
    title_bi = {compact[i:i + 2] for i in range(len(compact) - 1)}
    overlap = want["bigrams"] & title_bi
    why = matched[:4] or sorted(overlap)[:4]
    return 3 * len(matched) + len(overlap), why


def youtube_search(query: str, limit: int = 8) -> list[dict]:
    """Recent popular YouTube videos for a query (titles & views only, as a topic signal)."""
    try:
        from googleapiclient.discovery import build
        from upload_gdrive_helper import get_google_creds

        creds = get_google_creds(load_env_local(), "youtube", open_browser=False)
        yt = build("youtube", "v3", credentials=creds, cache_discovery=False)
        after = (dt.datetime.utcnow() - dt.timedelta(days=30)).strftime("%Y-%m-%dT%H:%M:%SZ")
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
            out.append({
                "title": html.unescape(i["snippet"]["title"]),
                "url": f"https://youtu.be/{vid}",
                "source": "YouTube 熱門",
                "views": v,
                "source_note": f"YouTube 觀看 {bilibili_source.format_views(v)}",
                "inspiration_only": True,
            })
        return out
    except Exception as exc:
        print(f"⚠️ YouTube 搜尋失敗（已略過）：{str(exc)[:160]}")
        return []

TOPIC_BATCHES_FILE = PROJECT_ROOT / ".auth" / "topic-batches.json"

RSS_SOURCES = [
    (
        "Google News 台灣 AI",
        "https://news.google.com/rss/search?q=AI+%E5%B7%A5%E5%85%B7+OR+AI+%E4%BB%A3%E7%90%86+OR+OpenAI+OR+Gemini+OR+Claude+OR+Meta+AI+when:3d&hl=zh-TW&gl=TW&ceid=TW:zh-Hant",
    ),
    (
        "TechNews 科技新報",
        "https://technews.tw/category/ai/feed/",
    ),
    (
        "iThome AI",
        "https://www.ithome.com.tw/rss",
    ),
    (
        "TechCrunch AI",
        "https://techcrunch.com/category/artificial-intelligence/feed/",
    ),
    (
        "The Verge AI",
        "https://www.theverge.com/rss/ai-artificial-intelligence/index.xml",
    ),
]

HIGH_SIGNAL_KEYWORDS = [
    ("免費", 4), ("free", 3), ("上線", 3), ("開放", 3), ("推出", 2), ("教學", 3),
    ("agent", 4), ("代理", 4), ("助理", 3), ("小幫手", 3),
    ("openai", 3), ("chatgpt", 3), ("gemini", 3), ("claude", 3), ("meta", 3),
    ("apple", 2), ("google", 2), ("perplexity", 3), ("notebooklm", 4),
    ("sora", 3), ("veo", 3), ("cursor", 3), ("copilot", 2), ("mcp", 2),
    ("隱私", 2), ("安全", 2), ("影片", 2), ("語音", 2), ("瀏覽器", 3),
]

ANGLE_TEMPLATES = [
    "10 分鐘實機設定教學＋防個資外洩開關＋5 大日常省時玩法",
    "免費實測！不懂電腦也能 10 分鐘上手的操作攻略與避坑指南",
    "跟 ChatGPT 差在哪？10 分鐘手把手帶你開通＋安全防雷設定",
    "上班族必看！10 分鐘設好背景自動省時工作流＋中英雙語教學",
    "最新 AI 工具完整開箱：從防山寨下載、隱私鎖定到 3 大生活實戰",
]


def google_news_url(query: str, days: int = 7) -> str:
    q = urllib.parse.quote(f"{query} when:{days}d")
    return f"https://news.google.com/rss/search?q={q}&hl=zh-TW&gl=TW&ceid=TW:zh-Hant"


def fetch_feed(name: str, url: str) -> list[dict]:
    req = urllib.request.Request(
        url,
        headers={"User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AI-Video-Studio/1.0"},
    )
    items: list[dict] = []
    try:
        with urllib.request.urlopen(req, timeout=14) as resp:
            raw = resp.read()
        root = ET.fromstring(raw)
        # RSS 2.0 <item> or Atom <entry>
        entries = root.findall(".//item") or root.findall(".//{http://www.w3.org/2005/Atom}entry")
        for el in entries[:15]:
            title_el = el.find("title")
            if title_el is None:
                title_el = el.find("{http://www.w3.org/2005/Atom}title")
            link_el = el.find("link")
            if link_el is None:
                link_el = el.find("{http://www.w3.org/2005/Atom}link")
            title = html.unescape((title_el.text or "").strip()) if title_el is not None else ""
            if not title:
                continue
            link = ""
            if link_el is not None:
                link = (link_el.text or "").strip() or link_el.attrib.get("href", "").strip()
            # Filter iThome general feed to AI-only
            if name == "iThome AI" and not re.search(r"AI|人工智慧|OpenAI|Gemini|Claude|Meta|LLM|模型|代理", title, re.I):
                continue
            items.append({"title": title, "url": link, "source": name})
    except Exception as exc:
        print(f"⚠️ 抓取 {name} 失敗（已略過）：{exc}")
    return items


def score_topic(item: dict, prefs: dict | None = None) -> int:
    t = item["title"].lower()
    score = preference_score(item["title"], prefs) if prefs else 0
    score += bilibili_source.popularity_bonus(int(item.get("views", 0) or 0))
    # Prefer Traditional Chinese titles slightly for Taiwan mass audience
    if re.search(r"[\u4e00-\u9fff]", item["title"]):
        score += 4
    for kw, pts in HIGH_SIGNAL_KEYWORDS:
        if kw in t:
            score += pts
    # Penalize pure stock/earnings/lawsuit stories that make poor hands-on tutorials
    for bad in ("財報", "股價", "市值", "收購傳聞", "earnings", "lawsuit", "ipo", "stock"):
        if bad in t:
            score -= 5
    return score


def query_terms(query: str) -> list[str]:
    return [x for x in re.split(r"[\s,，、]+", (query or "").lower()) if x]


def pick_top5(query: str = "", want_desc: str = "") -> list[dict]:
    prefs = load_prefs()
    pool: list[dict] = []
    want = parse_want(want_desc) if want_desc else None
    use_bili = bilibili_enabled()
    if want:
        for q in want["queries"]:
            for x in fetch_feed(f"Google News：{q}", google_news_url(q, days=14)):
                x["source"] = "Google News"
                pool.append(x)
        if use_bili:
            pool.extend(bilibili_source.search(want["queries"][0], days=30))
        pool.extend(youtube_search(want["queries"][0]))
    elif query:
        # Custom search: Google News for the query + general AI feeds filtered by the query terms
        pool.extend(fetch_feed(f"Google News：{query}", google_news_url(query)))
        pool.extend(fetch_feed(f"Google News：{query} AI", google_news_url(f"{query} AI")))
        terms = query_terms(query)
        for name, url in RSS_SOURCES[1:]:
            pool.extend(x for x in fetch_feed(name, url) if any(tm in x["title"].lower() for tm in terms))
        if use_bili:
            pool.extend(bilibili_source.search(query, days=30))
    else:
        for name, url in RSS_SOURCES:
            pool.extend(fetch_feed(name, url))
        # Standing focus directions set via /focus are searched every day too
        for f in prefs.get("focus", [])[:3]:
            pool.extend(fetch_feed(f"Google News：{f}", google_news_url(f, days=3)))
        if use_bili:
            # Topic radar: what Chinese-speaking viewers are watching right now (titles/views only)
            pool.extend(bilibili_source.fetch_popular_ai(limit=8))
            pool.extend(bilibili_source.search("AI 工具", days=14, limit=6))

    # Load user-queued pinned topics for regular daily Top-5 (never hijacks /search or /want)
    pinned: list[dict] = []
    if not query and not want_desc:
        pinned = load_pinned_topics(active_only=True, prefs=prefs)[:5]

    # Deduplicate by normalized prefix/keywords; drop topics previously marked 👎
    seen: set[str] = {norm_title(p["title"]) for p in pinned if p.get("title")}
    unique: list[dict] = []
    for item in pool:
        norm = norm_title(item["title"])
        if norm in seen or len(norm) < 4 or is_rejected(item["title"], prefs):
            continue
        seen.add(norm)
        item["score"] = score_topic(item, prefs)
        if want:
            rel, why = want_relevance(item["title"], want)
            if rel <= 0:
                continue
            item["score"] += rel * 2
            item["why"] = why
        unique.append(item)

    unique.sort(key=lambda x: x["score"], reverse=True)
    if query or want:
        selected = unique[:5]
    else:
        # Mix pinned custom topics first, then top Chinese + Bilibili + global for great variety
        remaining = max(0, 5 - len(pinned))
        bili = [x for x in unique if x.get("source") == bilibili_source.SOURCE_NAME]
        news = [x for x in unique if x not in bili]
        zh = [x for x in news if re.search(r"[\u4e00-\u9fff]", x["title"])]
        en = [x for x in news if not re.search(r"[\u4e00-\u9fff]", x["title"])]
        fill_pool = zh[: (3 if bili else 4)] + bili[:1] + en[:1]
        selected = list(pinned) + fill_pool[:remaining]
        if len(selected) < 5:
            for x in unique:
                if x not in selected:
                    selected.append(x)
                if len(selected) >= 5:
                    break

    top5 = selected[:5]
    for idx, t in enumerate(top5):
        # Clean Google News trailing " - MediaName" (preserve pinned custom titles verbatim)
        clean_title = t["title"].strip() if t.get("pinned_id") else re.sub(r"\s+-\s+[^-]{2,20}$", "", t["title"]).strip()
        t["title"] = clean_title
        if not t.get("angle"):
            t["angle"] = ANGLE_TEMPLATES[idx % len(ANGLE_TEMPLATES)]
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
    # Keep last 20 batches
    if len(batches) > 20:
        for k in list(batches.keys())[:-20]:
            batches.pop(k, None)
    TOPIC_BATCHES_FILE.parent.mkdir(parents=True, exist_ok=True)
    TOPIC_BATCHES_FILE.write_text(json.dumps(batches, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    today = dt.datetime.now().strftime("%Y/%m/%d")
    nums = ["1️⃣", "2️⃣", "3️⃣", "4️⃣", "5️⃣"]
    if want_desc:
        header = f"🎯 <b>依你的描述找題目（{today}）</b>\n「{html.escape(to_tw(want_desc))}」"
    elif query:
        header = f"🔎 <b>指定搜尋：{html.escape(query)}（{today}）</b>"
    else:
        header = f"🔥 <b>每日 AI 熱門選題 Top 5（{today}）</b>"
    lines = [
        header,
        "每題都可以：<b>選這題</b>（鎖定開工）／👍 符合／👎 不符合（之後不再出現，並學習你的口味）／✏️ 對這題提建議\n",
    ]
    if not topics:
        lines.append("（這次沒有找到符合的新話題，可以換個搜尋方向試試）\n")
    buttons = []
    for i, t in enumerate(topics):
        safe_title = html.escape(t["title"])
        safe_src = html.escape(t["source"])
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
    kind = "依描述找題目" if want_desc else ("指定搜尋" if query else "今日 5 大熱門 AI 話題")
    print(f"✅ 已推播{kind}至 Telegram（batch_id={batch_id}）")
    return batch_id


def main() -> None:
    parser = argparse.ArgumentParser(description="Daily Top-5 Hot AI Topics Scout")
    parser.add_argument("--send", action="store_true", help="Send Top-5 picker card to Telegram")
    parser.add_argument("--dry-run", action="store_true", help="Print Top-5 topics as JSON without sending")
    parser.add_argument("--query", default="", help="Custom search direction, e.g. \"Gemini 隱私設定\"")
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
