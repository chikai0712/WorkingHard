#!/usr/bin/env python3
"""
群益期貨商品清單診斷（Windows 執行）

用法：
    cd backend
    .venv\\Scripts\\python.exe capital_api\\list_futures.py

做的事：
  1. 登入 + 憑證 + 連報價主機
  2. 要求「期貨(2)」與「客製化期貨(9)」商品清單，看群益實際用什麼代碼
  3. 找出台指期（含 TX 的代碼），查商品資料並訂閱 20 秒看有沒有 Tick
"""

import logging
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
logging.basicConfig(level=logging.INFO, format="%(asctime)s %(message)s")

import comtypes.client  # noqa: E402

from capital_api.client import CapitalClient  # noqa: E402

lists = {}


class ListEvents:
    """額外掛在 SKQuoteLib 上的事件接收器，只收商品清單與連線訊息"""

    def OnNotifyCommodityListWithTypeNo(self, sMarketNo, bstrCommodityData):
        lists.setdefault(int(sMarketNo), []).append(bstrCommodityData)

    def OnConnection(self, nKind, nCode):
        if nKind not in (3001, 3003):
            print(f"  [OnConnection] {nKind} / {nCode}")


client = CapitalClient()
if not (client.connect() and client.login_quote() and client.wait_ready(60)):
    print("✗ 登入或報價連線失敗")
    sys.exit(1)
print(f"憑證：{'通過' if client.cert_ok else '失敗'}；帳號類別：{sorted({a.split(',')[0] for a in client.accounts})}")

sink = comtypes.client.GetEvents(client.skQ, ListEvents())  # 保留引用

for m in (2, 9, 0):
    n = client.skQ.SKQuoteLib_RequestStockList(m)
    print(f"要求商品清單 市場 {m}：{client.get_error_message(n)}（{n}）")
client.pump(10)

tx_codes = []
for m, chunks in sorted(lists.items()):
    text = "".join(chunks)
    print(f"\n== 市場 {m}：收到 {len(chunks)} 段，共 {len(text)} 字 ==")
    print("  開頭：" + text[:300].replace("\n", " | "))
    if m in (2, 9):
        for part in text.replace("\n", ";").split(";"):
            f = [x.strip() for x in part.split(",")]
            if f and f[0] and ("TX" in f[0].upper() or "台指" in part or "臺指" in part):
                tx_codes.append(f[0])
if not lists:
    print("\n✗ 沒有收到任何商品清單事件")

print(f"\n含 TX 的期貨代碼（前 20 個）：{tx_codes[:20]}")

for code in (["TX00", "TXF00"] + tx_codes[:5]):
    print(f"  查詢 {code}：{client.stock_info(code)}")

target = next((c for c in tx_codes if client.stock_info(c)), None) or "TX00"
before = client.event_counts.get("OnNotifyTicksLONG", 0)
_, n = client.skQ.SKQuoteLib_RequestTicks(0, target)
print(f"\n訂閱 {target} Tick：{client.get_error_message(n)}，等 20 秒…")
client.pump(20)
print(f"收到 Tick 事件 {client.event_counts.get('OnNotifyTicksLONG', 0) - before} 次；所有事件：{client.event_counts}")
client.disconnect()
