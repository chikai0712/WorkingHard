#!/bin/bash
# 自動同步腳本 - 每天早上 9:00 執行

# 設定 Notion 憑證
# 憑證放在專案根目錄的 .env（已 gitignore），不要寫死在這裡
SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
[ -f "$SCRIPT_DIR/../.env" ] && set -a && . "$SCRIPT_DIR/../.env" && set +a
: "${NOTION_TOKEN:?請在 .env 設定 NOTION_TOKEN}"
export NOTION_TOKEN
export NOTION_PARENT_PAGE_ID="3a9e8b22c10980368489f71471fb36da"

# 切換到專案目錄
cd /Users/ckchiu/Desktop/Project/06-DevTools/security-knowledge-base

# 記錄執行時間
echo "========================================" >> /tmp/notion-sync.log
echo "同步執行時間: $(date)" >> /tmp/notion-sync.log

# 執行同步
/usr/bin/python3 scripts/sync-to-notion-v2.py >> /tmp/notion-sync.log 2>&1

# 記錄完成
echo "同步完成: $(date)" >> /tmp/notion-sync.log
echo "========================================" >> /tmp/notion-sync.log
