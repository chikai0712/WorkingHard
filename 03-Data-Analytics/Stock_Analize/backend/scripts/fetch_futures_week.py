#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""回補最近數個日曆日的期貨歷史資料。"""

import os
import sys
from datetime import date, timedelta

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from database.session import SessionLocal, init_db
from crawler.futures_data_fetcher import FuturesDataFetcher


def main() -> int:
    days = int(sys.argv[1]) if len(sys.argv) > 1 else 7
    if days < 1 or days > 31:
        print("❌ 天數請設定在 1 到 31 之間")
        return 1

    init_db()
    end_date = date.today()
    start_date = end_date - timedelta(days=days - 1)
    print(f"🚀 回補期貨資料：{start_date} 至 {end_date}（共 {days} 天）")
    print("週末或休市日若無資料會自動跳過，同日期重跑會更新既有資料。")

    total_success = 0
    total_tasks = 0
    db = SessionLocal()
    try:
        fetcher = FuturesDataFetcher(db)
        for offset in range(days):
            target_date = start_date + timedelta(days=offset)
            if target_date.weekday() >= 5:
                print(f"⏭️ {target_date} 為週末，跳過")
                continue

            print(f"\n{'=' * 60}\n📅 回補日期：{target_date}\n{'=' * 60}")
            success_count, task_count = fetcher.fetch_and_save_all(target_date)
            total_success += success_count
            total_tasks += task_count

        print(f"\n✅ 回補完成：成功 {total_success}/{total_tasks} 個資料項目")
        return 0 if total_success > 0 else 1
    finally:
        db.close()


if __name__ == "__main__":
    sys.exit(main())
