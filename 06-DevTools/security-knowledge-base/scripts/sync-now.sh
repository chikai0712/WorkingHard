#!/bin/bash
# Notion 同步快速啟動腳本

echo "=========================================="
echo "  資安知識庫 → Notion 同步"
echo "=========================================="
echo ""

# 檢查環境變數
if [ -z "$NOTION_TOKEN" ]; then
    echo "❌ 未設定 NOTION_TOKEN"
    echo ""
    echo "請執行以下命令設定（將 YOUR_TOKEN 替換為實際 Token）："
    echo ""
    echo "  export NOTION_TOKEN='secret_your_token_here'"
    echo "  export NOTION_PARENT_PAGE_ID='your_page_id_here'"
    echo ""
    echo "取得 Token: https://www.notion.so/my-integrations"
    echo ""
    exit 1
fi

if [ -z "$NOTION_PARENT_PAGE_ID" ]; then
    echo "❌ 未設定 NOTION_PARENT_PAGE_ID"
    echo ""
    echo "請執行以下命令設定頁面 ID："
    echo ""
    echo "  export NOTION_PARENT_PAGE_ID='your_page_id_here'"
    echo ""
    echo "從 Notion 頁面 URL 取得頁面 ID（URL 最後的 32 個字元）"
    echo ""
    exit 1
fi

echo "✅ 環境變數已設定"
echo "   NOTION_TOKEN: ${NOTION_TOKEN:0:10}..."
echo "   NOTION_PARENT_PAGE_ID: ${NOTION_PARENT_PAGE_ID}"
echo ""

# 切換目錄
cd "$(dirname "$0")/.." || exit 1

# 顯示將要同步的檔案
echo "📁 掃描 Markdown 檔案..."
file_count=$(find . -name "*.md" -type f | grep -v ".git" | grep -v "scripts/" | grep -v "README.md" | wc -l | tr -d ' ')
echo "   找到 $file_count 個檔案"
echo ""

# 執行同步
echo "🚀 開始同步..."
echo ""
python3 scripts/sync-to-notion.py

exit_code=$?

if [ $exit_code -eq 0 ]; then
    echo ""
    echo "=========================================="
    echo "✨ 同步完成！"
    echo "=========================================="
else
    echo ""
    echo "=========================================="
    echo "❌ 同步失敗（錯誤代碼: $exit_code）"
    echo "=========================================="
fi

exit $exit_code
