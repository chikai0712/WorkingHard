#!/usr/bin/env python3
"""完整的 Notion 連線診斷工具"""

from notion_client import Client
import json
import os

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
TOKEN = os.environ.get("NOTION_TOKEN", "")
PAGE_ID = "3a9e8b22c10980368489f71471fb36da"

client = Client(auth=TOKEN)

print("="*60)
print("  Notion 完整診斷")
print("="*60)

# 測試 1: Token 驗證
print("\n[1/4] 測試 Token 有效性...")
try:
    me = client.users.me()
    print(f"✅ Token 有效")
    print(f"   Bot ID: {me.get('id', 'N/A')}")
    print(f"   Bot Name: {me.get('name', 'N/A')}")
except Exception as e:
    print(f"❌ Token 無效: {e}")
    exit(1)

# 測試 2: 列出可存取的頁面
print("\n[2/4] 列出 Integration 可存取的頁面...")
try:
    search_results = client.search(filter={"property": "object", "value": "page"}, page_size=10)
    pages = search_results.get('results', [])
    
    if pages:
        print(f"✅ 找到 {len(pages)} 個可存取的頁面:")
        for page in pages:
            title = page.get('properties', {}).get('title', {}).get('title', [{}])[0].get('plain_text', 'Untitled')
            page_id = page.get('id', 'N/A')
            print(f"   - {title} (ID: {page_id})")
    else:
        print("⚠️  沒有找到任何可存取的頁面")
        print("   這表示 Integration 沒有被授權存取任何頁面")
except Exception as e:
    print(f"❌ 搜尋失敗: {e}")

# 測試 3: 嘗試存取目標頁面
print(f"\n[3/4] 測試存取目標頁面 (ID: {PAGE_ID})...")
try:
    page = client.pages.retrieve(page_id=PAGE_ID)
    print(f"✅ 成功存取頁面")
    title = page.get('properties', {}).get('title', {}).get('title', [{}])[0].get('plain_text', 'Untitled')
    print(f"   頁面標題: {title}")
except Exception as e:
    error_msg = str(e)
    print(f"❌ 無法存取: {error_msg}")
    
    if "403" in error_msg or "Forbidden" in error_msg:
        print("\n📌 診斷結果: Integration 沒有存取此頁面的權限")
        print("\n解決方法:")
        print("1. 開啟 Notion 頁面")
        print("2. 點擊右上角 '...' 選單")
        print("3. 選擇 'Connections' 或 '連接'")
        print("4. 點擊 '+ Add connection'")
        print("5. 選擇你的 Integration")
        print("\n或者在頁面內容區域輸入 '@Integration' 並選擇你的 Integration")
    elif "404" in error_msg:
        print("\n📌 診斷結果: 頁面不存在或 ID 錯誤")
        print("\n請確認頁面 URL 並重新提取頁面 ID")

# 測試 4: 檢查 Integration 設定
print("\n[4/4] Integration 設定建議...")
print("   - 確認 Integration 有 'Read content' 權限")
print("   - 確認 Integration 有 'Update content' 權限")
print("   - 確認 Integration 有 'Insert content' 權限")

print("\n" + "="*60)
print("  診斷完成")
print("="*60)
