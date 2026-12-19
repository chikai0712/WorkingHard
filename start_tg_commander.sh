#!/bin/bash
# TG Commander 啟動腳本
# 用法：bash start_tg_commander.sh

cd /Users/ckchiu/Desktop/Project

# 建立 venv（如果不存在）
if [ ! -d ".venv" ]; then
    echo "[INFO] 建立虛擬環境..."
    python3 -m venv .venv
fi

# 啟動 venv
source .venv/bin/activate

# 安裝依賴
echo "[INFO] 檢查依賴..."
pip install pyTelegramBotAPI --quiet

# 啟動 TG Commander：帳密從 vault（~/brain-vault）取得，需要 Touch ID 授權
echo "[INFO] 啟動 TG Commander..."
if command -v vault >/dev/null 2>&1; then
    exec vault run telegram-bot -- python3 tg_commander.py
else
    echo "[WARN] 找不到 vault 指令，改讀 .env.tg_commander（請改用 vault，見 brain repo 的 vault 分支 README）"
    exec python3 tg_commander.py
fi
