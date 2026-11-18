#!/usr/bin/env python3
"""
群益 API 連線診斷（在 Windows 電腦執行）

用法：
    cd backend
    python capital_api\\check_capital.py            # 預設訂閱 TX00，收 30 秒
    python capital_api\\check_capital.py 60 TX00AM  # 收 60 秒、只要日盤

會依序檢查：SKCOM 元件 → 登入 → 同意書 → 報價主機 → 商品載入（3003）→ 訂閱 → 收 Tick
"""

import logging
import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
logging.basicConfig(level=logging.INFO, format="%(asctime)s %(message)s")

secs = int(sys.argv[1]) if len(sys.argv) > 1 else 30
code = sys.argv[2] if len(sys.argv) > 2 else os.getenv("CAPITAL_FUTURES_CODE", "TX00")


def step(ok, msg):
    print(("  ✓ " if ok else "  ✗ ") + msg)
    if not ok:
        print("\n診斷停止。把上面的訊息貼給 Claude 協助判斷。")
        sys.exit(1)


print("== 1. SKCOM 元件 ==")
from capital_api.client import SKCOM_AVAILABLE, SKCOM_ERROR, CapitalClient  # noqa: E402
step(sys.platform == "win32", f"作業系統：{sys.platform}（必須是 Windows）")
step(SKCOM_AVAILABLE, "SKCOM 已載入" if SKCOM_AVAILABLE else f"SKCOM 載入失敗：{SKCOM_ERROR}")

print("== 2. 登入 ==")
client = CapitalClient()
step(client.connect(), "登入成功")
print(f"  憑證驗證：{'✓ 通過' if client.cert_ok else '✗ 失敗'}")
print("  交易帳號：" + ("、".join(client.accounts) if client.accounts else "（沒有收到）"))

print("== 3. API 同意書 ==")
info = client.check_agreement()
print("  " + ("\n  ".join(info) if info else "（沒有收到同意書資訊，若後面出現 3031 代表未簽署期貨 API 同意書）"))

print("== 4. 報價主機 ==")
step(client.login_quote(), "已送出連線要求")
step(client.wait_ready(60), "報價商品載入完成（3003）")

print(f"== 5. 訂閱 {code} ==")
from capital_api.futures_subscriber import FuturesSubscriber  # noqa: E402
ticks = []
sub = FuturesSubscriber(client)
step(sub.subscribe_txf(tick_callback=ticks.append, product_code=code), "訂閱成功")

print(f"== 6. 收 Tick {secs} 秒（非交易時間可能收不到）==")
end = time.monotonic() + secs
shown = 0
while time.monotonic() < end:
    client.pump(1)
    while shown < len(ticks) and shown < 5:
        t = ticks[shown]
        print(f"  {t['time']}  價 {t['price']}  量 {t['volume']}  買 {t['bid']} 賣 {t['ask']}{'（試撮）' if t['simulate'] else ''}")
        shown += 1
print(f"  共收到 {len(ticks)} 筆 Tick")
print(f"  收到的報價事件：{client.event_counts}")
if ticks:
    print("\n✓ 群益報價可以正常使用")
else:
    print("\n== 7. 進一步檢查 ==")
    for c in [code, "TX00", "TX00AM", "MTX00", "2330"]:
        print(f"  {c}: {client.stock_info(c)}")
    n = client.request_quote(code)
    print(f"  改用即時報價訂閱 {code}：{client.get_error_message(n)}，再等 15 秒…")
    before = dict(client.event_counts)
    client.pump(15)
    print(f"  收到的報價事件：{client.event_counts}（之前 {before}）")
    print(f"  {code} 最新：{client.stock_info(code)}")
    print("\n⚠ 連線成功但沒收到 Tick：若現在是交易時間（日盤 08:45–13:45、夜盤 15:00–05:00），請把訊息貼給 Claude")
client.disconnect()
