#!/usr/bin/env python3
"""
把資料庫匯出成「單一檔案」，方便搬到另一台電腦（Mac → Windows）

SQLite 開著 WAL 模式時，最新資料可能還在 stock_data.db-wal 裡，直接複製 .db 會少資料。
這支程式用 SQLite 官方備份功能，產生一個完整、乾淨的檔案。系統執行中也可以跑。

用法：
    cd backend
    python scripts/export_db.py                 → 產生 backend/stock_data_export.db
    python scripts/export_db.py 目的地路徑.db

到新電腦：先停止系統，把檔案改名成 stock_data.db 放到 backend\\ 底下（覆蓋前先備份舊的）。
"""

import os
import sqlite3
import sys

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(HERE, "stock_data.db")


def main():
    dst = os.path.abspath(sys.argv[1]) if len(sys.argv) > 1 else os.path.join(HERE, "stock_data_export.db")
    if not os.path.exists(SRC):
        print(f"找不到資料庫：{SRC}")
        return 1
    if os.path.exists(dst):
        os.remove(dst)
    src = sqlite3.connect(SRC, timeout=30)
    out = sqlite3.connect(dst)
    src.backup(out)
    out.execute("PRAGMA journal_mode=DELETE")
    out.commit()
    rows = []
    for (name,) in out.execute("SELECT name FROM sqlite_master WHERE type='table' ORDER BY name"):
        n = out.execute(f'SELECT COUNT(*) FROM "{name}"').fetchone()[0]
        if n:
            rows.append((name, n))
    out.close()
    src.close()
    print(f"✓ 已匯出：{dst}（{os.path.getsize(dst) / 1024 / 1024:.1f} MB）")
    for name, n in rows:
        print(f"  {name:28s} {n:>8,d} 筆")
    return 0


if __name__ == "__main__":
    sys.exit(main())
