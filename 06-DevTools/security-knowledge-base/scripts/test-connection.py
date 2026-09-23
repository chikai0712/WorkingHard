#!/usr/bin/env python3
"""測試 Notion API 連線與權限"""

import os
from notion_client import Client

def _load_local_env():
    """從專案根目錄的 .env（已 gitignore）載入 NOTION_TOKEN 等設定"""
    env_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".env")
    if os.path.exists(env_path):
        with open(env_path, encoding="utf-8") as fh:
            for line in fh:
                line = line.strip()
                if line and not line.startswith("#") and "=" in line:
                    k, v = line.split("=", 1)
                    os.environ.setdefault(k.strip(), v.strip().strip("'\""))

_load_local_env()
NOTION_TOKEN = os.environ.get("NOTION_TOKEN", "")
NOTION_PARENT_PAGE_ID = "3a9e8b22c10980368489f71471fb36da"

print("="*60)
print("  Notion 連線測試")
print("="*60)

try:
    client = Client(auth=NOTION_TOKEN)
    print("\n✅ Token 有效，成功建立連線")
    
    print("\n🔍 測試存取頁面...")
    page = client.pages.retrieve(page_id=NOTION_PARENT_PAGE_ID)
    
    print("✅ 成功存取頁面！")
    print(f"   頁面標題: {page.get('properties', {}).get('title', {})}")
    print(f"   頁面 ID: {NOTION_PARENT_PAGE_ID}")
    print("\n🎉 權限設定正確！可以執行同步腳本了。")
    
except Exception as e:
    error_msg = str(e)
    print(f"\n❌ 錯誤: {error_msg}")
    
    if "object not found" in error_msg.lower() or "Could not find" in error_msg:
        print("\n📌 問題診斷：Integration 無法存取這個頁面")
        print("\n解決方法：")
        print("1. 開啟 Notion 頁面: https://app.notion.com/p/3a9c57f4de3480e5b0aafd970f10f68d")
        print("2. 在頁面內容區域輸入: @Integration")
        print("3. 從下拉選單選擇你的 Integration")
        print("4. 或者在頁面右上角 ... 選單 → Add connections → 選擇 Integration")
        print("\n📺 參考影片: https://www.notion.so/help/add-and-manage-connections-with-the-api")
    
    elif "unauthorized" in error_msg.lower():
        print("\n📌 問題診斷：Token 可能無效或已過期")
        print("請檢查: https://www.notion.so/my-integrations")
    
    else:
        print("\n📌 其他錯誤，請檢查網路連線或稍後再試")

print("\n" + "="*60)
