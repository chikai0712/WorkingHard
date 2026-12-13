#!/usr/bin/env python3
"""
Bilibili as a *topic radar* (titles + view counts only).

Only metadata is read: title, view count, publish date, link. Videos, audio, subtitles and
scripts are never downloaded or reused — topics found here are re-researched from primary
sources and produced as original videos (see the originality note in the production brief).

Bilibili has no public official API; these are the public web endpoints the site itself uses.
Anything unexpected (anti-crawler, schema change, network) returns [] so the daily picker
simply continues with the other sources. Disable with BILIBILI_TOPICS=off in .env.local.
"""
from __future__ import annotations

import hashlib
import html
import json
import re
import time
import urllib.parse
import urllib.request
from functools import reduce

UA = "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0 Safari/537.36"
SOURCE_NAME = "B站熱門"

# AI / tech filter for the general popular list
AI_PATTERN = re.compile(
    r"AI|人工智能|人工智慧|大模型|GPT|ChatGPT|Claude|Gemini|DeepSeek|豆包|通义|千问|Kimi|智谱|文心|元宝|"
    r"Sora|Midjourney|Stable ?Diffusion|Copilot|Cursor|Agent|智能体|生成式|AIGC|机器人|自动化|提示词|Prompt|LLM|模型",
    re.I,
)

# Only tutorial-friendly partitions; drop entertainment / sketches
TECH_TNAME = re.compile(r"科技|数码|數碼|知识|知識|科普|计算机|計算機|软件|軟件|人工智能|学习|學習|职业|職業|职场|職場|教程|资讯|資訊|极客|極客|评测|評測")
EXCLUDE_TITLE = re.compile(r"搞笑|小品|鬼畜|整活|段子|相声|相聲|配音秀|恶搞|惡搞|沙雕|名场面|名場面|cos|动画|動畫|漫画|漫畫|游戏实况|遊戲實況|MMD", re.I)


def is_tutorial_topic(title: str, tname: str = "") -> bool:
    if EXCLUDE_TITLE.search(title or ""):
        return False
    return not tname or bool(TECH_TNAME.search(tname))


# WBI signature (used by the site's own search endpoint)
_MIXIN_TAB = [
    46, 47, 18, 2, 53, 8, 23, 32, 15, 50, 10, 31, 58, 3, 45, 35, 27, 43, 5, 49,
    33, 9, 42, 19, 29, 28, 14, 39, 12, 38, 41, 13, 37, 48, 7, 16, 24, 55, 40,
    61, 26, 17, 0, 1, 60, 51, 30, 4, 22, 25, 54, 21, 56, 59, 6, 63, 57, 62, 11,
    36, 20, 34, 44, 52,
]
_wbi_cache: dict = {}


def _get(url: str, cookie: str = "", timeout: int = 12) -> dict:
    headers = {"User-Agent": UA, "Referer": "https://www.bilibili.com/", "Accept": "application/json"}
    if cookie:
        headers["Cookie"] = cookie
    req = urllib.request.Request(url, headers=headers)
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return json.loads(resp.read().decode("utf-8"))


def _clean_title(t: str) -> str:
    return html.unescape(re.sub(r"<[^>]+>", "", t or "")).strip()


def _to_tw(text: str) -> str:
    try:
        import zhconv

        return zhconv.convert(text, "zh-tw")
    except Exception:
        return text


def _to_cn(text: str) -> str:
    try:
        import zhconv

        return zhconv.convert(text, "zh-cn")
    except Exception:
        return text


def format_views(n: int) -> str:
    if n >= 100_000_000:
        return f"{n / 100_000_000:.1f} 億"
    if n >= 10_000:
        return f"{n / 10_000:.0f} 萬"
    return str(n)


def popularity_bonus(views: int) -> int:
    if views >= 1_000_000:
        return 6
    if views >= 300_000:
        return 4
    if views >= 100_000:
        return 2
    return 0


def _item(title: str, bvid: str, views: int, pubdate: int, extra: str = "") -> dict:
    title_tw = _to_tw(_clean_title(title))
    return {
        "title": title_tw,
        "url": f"https://www.bilibili.com/video/{bvid}" if bvid else "",
        "source": SOURCE_NAME,
        "views": int(views or 0),
        "pubdate": int(pubdate or 0),
        "source_note": f"B站播放 {format_views(int(views or 0))}" + (f" · {_to_tw(extra)}" if extra else ""),
        "inspiration_only": True,
    }


def fetch_popular_ai(limit: int = 8, pages: int = 2) -> list[dict]:
    """Site-wide popular list filtered to AI / tech titles."""
    out: list[dict] = []
    try:
        for pn in range(1, pages + 1):
            data = _get(f"https://api.bilibili.com/x/web-interface/popular?ps=50&pn={pn}")
            if data.get("code") != 0:
                break
            for v in (data.get("data") or {}).get("list", []) or []:
                title = v.get("title", "")
                if any(o["url"].endswith(v.get("bvid", "-")) for o in out):
                    continue
                if not AI_PATTERN.search(title) or not is_tutorial_topic(title, v.get("tname", "")):
                    continue
                out.append(
                    _item(title, v.get("bvid", ""), (v.get("stat") or {}).get("view", 0), v.get("pubdate", 0), v.get("tname", ""))
                )
            if len(out) >= limit:
                break
    except Exception as exc:
        print(f"⚠️ B站熱門抓取失敗（已略過）：{str(exc)[:160]}")
    return out[:limit]


def _wbi_keys() -> tuple[str, str]:
    if _wbi_cache.get("exp", 0) > time.time():
        return _wbi_cache["img"], _wbi_cache["sub"]
    data = _get("https://api.bilibili.com/x/web-interface/nav")
    wbi = (data.get("data") or {}).get("wbi_img") or {}
    img = wbi.get("img_url", "").rsplit("/", 1)[-1].split(".")[0]
    sub = wbi.get("sub_url", "").rsplit("/", 1)[-1].split(".")[0]
    if not img or not sub:
        raise RuntimeError("無法取得 WBI key")
    _wbi_cache.update({"img": img, "sub": sub, "exp": time.time() + 3600})
    return img, sub


def _buvid_cookie() -> str:
    if _wbi_cache.get("cookie"):
        return _wbi_cache["cookie"]
    try:
        d = (_get("https://api.bilibili.com/x/frontend/finger/spi").get("data") or {})
        cookie = f"buvid3={d.get('b_3', '')}; buvid4={d.get('b_4', '')}"
    except Exception:
        cookie = ""
    _wbi_cache["cookie"] = cookie
    return cookie


def sign_wbi(params: dict, img_key: str, sub_key: str, now: int | None = None) -> dict:
    orig = img_key + sub_key
    mixin = reduce(lambda s, i: s + orig[i], _MIXIN_TAB, "")[:32]
    p = dict(params)
    p["wts"] = int(now if now is not None else time.time())
    p = dict(sorted(p.items()))
    p = {k: "".join(ch for ch in str(v) if ch not in "!'()*") for k, v in p.items()}
    query = urllib.parse.urlencode(p)
    p["w_rid"] = hashlib.md5((query + mixin).encode()).hexdigest()
    return p


def search(keyword: str, days: int = 30, limit: int = 8) -> list[dict]:
    """Video search for a keyword, keeping recent results, sorted by views."""
    out: list[dict] = []
    try:
        img, sub = _wbi_keys()
        params = sign_wbi({"search_type": "video", "keyword": _to_cn(keyword), "page": 1, "order": "click"}, img, sub)
        data = _get(
            "https://api.bilibili.com/x/web-interface/wbi/search/type?" + urllib.parse.urlencode(params),
            cookie=_buvid_cookie(),
        )
        if data.get("code") != 0:
            print(f"⚠️ B站搜尋回應異常（已略過）：code={data.get('code')} {data.get('message', '')}")
            return []
        cutoff = time.time() - days * 86400
        for v in (data.get("data") or {}).get("result", []) or []:
            if v.get("type", "video") != "video":
                continue
            if v.get("pubdate", 0) and v["pubdate"] < cutoff:
                continue
            if not is_tutorial_topic(_clean_title(v.get("title", "")), v.get("typename", "")):
                continue
            out.append(_item(v.get("title", ""), v.get("bvid", ""), v.get("play", 0), v.get("pubdate", 0), v.get("typename", "")))
    except Exception as exc:
        print(f"⚠️ B站搜尋失敗（已略過）：{str(exc)[:160]}")
    out.sort(key=lambda x: x["views"], reverse=True)
    return out[:limit]


ORIGINALITY_NOTE = (
    "此題的靈感來自影片平台（B 站／YouTube）的熱門影片，只能參考「題目」本身：不得下載、翻譯、剪輯或改寫原影片的畫面、配音、字幕或逐字稿，"
    "也不要模仿其標題與結構；請重新查證一手資料（官方公告、產品頁、可信媒體），用台灣用語與繁體中文原創製作。"
)
