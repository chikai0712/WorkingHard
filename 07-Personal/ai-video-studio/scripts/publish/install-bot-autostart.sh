#!/usr/bin/env bash
set -euo pipefail

# Clean detached background launcher for Telegram Approval & Daily Topics Bot.
# Note: macOS TCC blocks launchd agents from reading ~/Desktop directly,
# so we launch cleanly via nohup from Terminal (which holds Desktop permission
# and stays running in the background even after you close the Terminal window).

SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
PROJECT_ROOT="$(cd "$SCRIPT_DIR/../.." && pwd)"
PLIST_PATH="$HOME/Library/LaunchAgents/com.ckchiu.ai-video-studio.tgbot.plist"
LOG_DIR="$PROJECT_ROOT/.auth/logs"
PID_FILE="$LOG_DIR/tgbot.pid"
mkdir -p "$LOG_DIR"

# 1. Remove previous launchd plist if present (avoids macOS ~/Desktop TCC PermissionError)
if [[ -f "$PLIST_PATH" ]]; then
  launchctl unload "$PLIST_PATH" 2>/dev/null || true
  rm -f "$PLIST_PATH"
fi

# 2. Stop any existing bot instance cleanly
if [[ -f "$PID_FILE" ]]; then
  OLD_PID="$(cat "$PID_FILE" 2>/dev/null || true)"
  if [[ -n "$OLD_PID" ]]; then
    kill "$OLD_PID" 2>/dev/null || true
  fi
  rm -f "$PID_FILE"
fi
pkill -f "scripts/publish/telegram-approval-bot.py --serve" 2>/dev/null || true
sleep 1

# 3. Reset logs & start unbuffered (-u) in background
: > "$LOG_DIR/tgbot.stdout.log"
: > "$LOG_DIR/tgbot.stderr.log"

cd "$PROJECT_ROOT"
nohup "$PROJECT_ROOT/.venv/bin/python" -u "$PROJECT_ROOT/scripts/publish/telegram-approval-bot.py" --serve --mode polling \
  >> "$LOG_DIR/tgbot.stdout.log" 2>> "$LOG_DIR/tgbot.stderr.log" </dev/null &
NEW_PID=$!
echo "$NEW_PID" > "$PID_FILE"

sleep 2
if kill -0 "${NEW_PID}" 2>/dev/null; then
  echo "✅ Telegram 監聽機器人已在背景成功啟動！（PID: ${NEW_PID}，關掉終端機視窗也會繼續跑）"
  echo "--- 目前狀態 ---"
  cat "$LOG_DIR/tgbot.stdout.log"
  echo "🛑 若要停止：kill \$(cat \"${PID_FILE}\")"
else
  echo "❌ 啟動失敗，錯誤訊息如下："
  cat "$LOG_DIR/tgbot.stderr.log"
  exit 1
fi
