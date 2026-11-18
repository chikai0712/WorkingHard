"""Telegram 推播：用職缺專用的 bot，推到職缺專用頻道。"""
from __future__ import annotations

import html
import logging
import os
import time

import requests

log = logging.getLogger(__name__)
API = "https://api.telegram.org/bot{token}/sendMessage"
LIMIT = 3900  # Telegram 單則上限 4096，留緩衝


def job_card(r: dict, idx: int) -> str:
    e = html.escape
    gaps = "；".join(r.get("ai_gaps") or [])[:200]
    also = r.get("also_on") or []
    src = r["source"] + ("、" + "、".join(a["source"] for a in also) if also else "")
    lines = [
        f"<b>{idx}. [{e(r.get('ai_grade') or '?')}] {e(r['title'])}</b>",
        f"{e(r['company'])}｜{e(r['location'] or '')}{'｜可遠端' if r.get('is_remote') else ''}",
        f"薪資：{e(r.get('salary_raw') or '未提供')}　來源：{e(src)}",
    ]
    if r.get("ai_summary"):
        lines.append("✔ " + e(r["ai_summary"])[:220])
    if gaps:
        lines.append("△ 缺口：" + e(gaps))
    lines.append(f'<a href="{e(r["url"])}">開啟職缺</a>　<code>{e(r["job_uid"])}</code>')
    return "\n".join(lines)


def build_messages(rows: list[dict], counts: dict) -> list[str]:
    head = (f"<b>今日精選職缺 {len(rows)} 筆</b>\n"
            f"資料庫：新 {counts.get('PENDING_SCORE', 0)}／初篩排除 {counts.get('FILTERED_OUT', 0)}／"
            f"已推播 {counts.get('NOTIFIED', 0)}／已投遞 {counts.get('APPLIED', 0)}\n"
            "想投哪一筆，在 Claude 說「幫我做 job_uid 的履歷」即可。")
    msgs, cur = [], head
    for i, r in enumerate(rows, 1):
        card = job_card(r, i)
        if len(cur) + len(card) + 2 > LIMIT:
            msgs.append(cur)
            cur = card
        else:
            cur += "\n\n" + card
    msgs.append(cur)
    return msgs


def send(messages: list[str], token: str | None = None, chat_id: str | None = None, dry_run: bool = False) -> int:
    token = token or os.getenv("TELEGRAM_BOT_TOKEN")
    chat_id = chat_id or os.getenv("TELEGRAM_CHAT_ID")
    if dry_run or not token or not chat_id:
        for m in messages:
            print(m, "\n" + "-" * 40)
        if not dry_run:
            log.warning("未設定 TELEGRAM_BOT_TOKEN／TELEGRAM_CHAT_ID，只印在畫面上")
        return 0
    sent = 0
    for m in messages:
        r = requests.post(API.format(token=token), data={"chat_id": chat_id, "text": m, "parse_mode": "HTML",
                                                          "disable_web_page_preview": "true"}, timeout=20)
        if not r.ok:
            raise RuntimeError(f"Telegram 發送失敗 {r.status_code}：{r.text[:200]}")
        sent += 1
        time.sleep(1)
    return sent
