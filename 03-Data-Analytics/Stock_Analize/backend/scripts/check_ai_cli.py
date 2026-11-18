#!/usr/bin/env python3
"""
檢查本機 AI CLI（claude / codex / gemini）是否可用，並各做一次小測試

用法：cd backend && python scripts/check_ai_cli.py          短提示測試
      python scripts/check_ai_cli.py --long   另外加一段約 2 萬字的資料，確認長提示（實際分析的大小）也送得進去
"""

import asyncio
import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from dotenv import load_dotenv  # noqa: E402

load_dotenv()

from ai_judge.providers import build_providers_from_env, extract_json  # noqa: E402

PING_SYS = "你是測試程式。只輸出一個 JSON 物件，不要其他文字。"
PING_USER = '請原樣輸出：{"direction": "neutral", "confidence": 0.5, "action": "watch", "reasons": ["連線測試"]}'


LONG = "--long" in sys.argv
FILLER = "\n".join(f"參考資料第{i}行：收盤 {20000 + i} 點，外資買超 {i} 億，\"引號\" & <符號> | 測試" for i in range(500))


async def ping(p):
    t0 = time.monotonic()
    user = (FILLER + "\n\n以上資料可忽略。" + PING_USER) if LONG else PING_USER
    try:
        raw = await p.complete(PING_SYS, user)
        data = extract_json(raw)
        ok = data.get("direction") == "neutral"
        return p.name, ok, f"{time.monotonic() - t0:.1f}s", "" if ok else raw[:200]
    except Exception as e:
        return p.name, False, f"{time.monotonic() - t0:.1f}s", str(e)[:300]


async def main():
    providers, skipped = build_providers_from_env()
    print("== 評審成員 ==")
    for p in providers:
        print(f"  ✓ {p.name:7s} {p.mode:4s} {' '.join(getattr(p, 'cmd', ['']))}  模型：{p.model}")
    for s in skipped:
        print(f"  ✗ {s}")
    if not providers:
        print("\n沒有可用成員。請安裝並登入 claude / codex / gemini CLI。")
        return 1
    print(f"\n== 連線測試{'（長提示 %d 字）' % len(FILLER) if LONG else ''}（每個約 5～60 秒）==")
    results = await asyncio.gather(*(ping(p) for p in providers))
    for name, ok, dt, msg in results:
        print(f"  {'✓' if ok else '✗'} {name:7s} {dt:>6s}  {msg}")
    return 0 if all(r[1] for r in results) else 2


if __name__ == "__main__":
    sys.exit(asyncio.run(main()))
