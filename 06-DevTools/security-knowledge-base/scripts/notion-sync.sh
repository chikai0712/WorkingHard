#!/bin/bash

# Notion 同步快速啟動腳本

echo "======================================"
echo "  資安知識庫 → Notion 同步工具"
echo "======================================"
echo ""

# 檢查 Python
if ! command -v python3 &> /dev/null; then
    echo "❌ 錯誤：未安裝 Python 3"
    echo "   請先安裝：brew install python3"
    exit 1
fi

# 檢查套件
if ! python3 -c "import notion_client" 2>/dev/null; then
    echo "📦 正在安裝依賴套件..."
    pip3 install -r "$(dirname "$0")/requirements.txt"
    echo ""
fi

# 檢查環境變數
if [ -z "$NOTION_TOKEN" ]; then
    echo "❌ 錯誤：未設定 NOTION_TOKEN"
    echo ""
    echo "請執行："
    echo "  export NOTION_TOKEN='your_token_here'"
    echo ""
    echo "📖 詳細說明請參考："
    echo "  $(dirname "$0")/NOTION_SYNC_GUIDE.md"
    exit 1
fi

if [ -z "$NOTION_PARENT_PAGE_ID" ]; then
    echo "❌ 錯誤：未設定 NOTION_PARENT_PAGE_ID"
    echo ""
    echo "請執行："
    echo "  export NOTION_PARENT_PAGE_ID='your_page_id_here'"
    echo ""
    echo "📖 詳細說明請參考："
    echo "  $(dirname "$0")/NOTION_SYNC_GUIDE.md"
    exit 1
fi

# 執行同步
echo "✅ 環境檢查通過，開始同步..."
echo ""

python3 "$(dirname "$0")/sync-to-notion.py"

echo ""
echo "======================================"
echo "  完成！"
echo "======================================"
