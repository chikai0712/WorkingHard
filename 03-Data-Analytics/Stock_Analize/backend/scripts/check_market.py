#!/usr/bin/env python3
"""
試抓台股大盤資料（HiStock 即時頁 + TWSE 加權指數日 K）

用法：cd backend && python scripts/check_market.py
解析失敗時，原始頁面會存在 backend/data/histock_market_last.html
"""

import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from crawler.histock_market import DEBUG_HTML, fetch_market_snapshot  # noqa: E402
from data_adapters.taiex import TaiexAdapter  # noqa: E402
from screener.rules import evaluate  # noqa: E402

print("== HiStock 台股大盤 ==")
s = fetch_market_snapshot(force=True)
print(json.dumps({k: s.get(k) for k in ("ok", "error", "quote", "breadth")}, ensure_ascii=False, indent=2))
for r in (s.get("inst_flow") or [])[:3]:
    print("  法人累積", r)
if not s.get("ok"):
    print(f"\n✗ 解析不到報價，原始頁面：{DEBUG_HTML}")

print("\n== TWSE 加權指數日 K（近 2 個月，約 15 秒）==")
df = TaiexAdapter().get_daily(months=2)
if df is None:
    print("✗ 抓不到")
else:
    print(df.tail(3))
    if len(df) >= 21:
        e = evaluate(df)
        print({k: e[k] for k in ("as_of", "price", "ma20", "rsi14", "health_score", "rule_suggestion")})

print("\n== HiStock 籌碼子頁（三大法人 / 選擇權 / 融資融券），並存進資料庫 ==")
from dotenv import load_dotenv  # noqa: E402
load_dotenv()
from database.session import SessionLocal, init_db  # noqa: E402
from ai_judge.chips_store import load_chips, summarize_chips, update_chips  # noqa: E402

init_db()
db = SessionLocal()
try:
    res = update_chips(db)
    print(f"各頁解析到的天數：{res['pages']}；本次寫入 {res['updated']} 筆；資料庫共 {res['total_days']} 天")
    for name, n in res["pages"].items():
        if not n:
            print(f"  ✗ {name} 沒解析到資料，原始頁面：backend/data/histock_{name}_last.html")
    rows = load_chips(db, 22)
    if rows:
        print("最新一天：", rows[-1])
        print("一個月摘要：", json.dumps(summarize_chips(rows), ensure_ascii=False, indent=2))
finally:
    db.close()
