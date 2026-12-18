#!/usr/bin/env bash
# ==============================================================================
# AI 條條通 — macOS Background Bot Manager (LaunchAgent + TCC-safe nohup fallback)
#
# Usage:
#   bash scripts/macos/manage-mac-bot.sh install    # enable auto-start & start now
#   bash scripts/macos/manage-mac-bot.sh start      # start / restart bot
#   bash scripts/macos/manage-mac-bot.sh stop       # stop bot cleanly
#   bash scripts/macos/manage-mac-bot.sh status     # show running state & mode
#   bash scripts/macos/manage-mac-bot.sh logs       # tail recent stdout/stderr logs
#   bash scripts/macos/manage-mac-bot.sh uninstall  # remove LaunchAgent & stop bot
# ==============================================================================
set -euo pipefail

ACTION="${1:-status}"
SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
PROJECT_ROOT="$(cd "$SCRIPT_DIR/../.." && pwd)"
LOG_DIR="$PROJECT_ROOT/.auth/logs"
PID_FILE="$LOG_DIR/tgbot.pid"
LABEL="com.ai-video-studio.tgbot"
PLIST_PATH="$HOME/Library/LaunchAgents/${LABEL}.plist"
LEGACY_PLIST="$HOME/Library/LaunchAgents/com.ckchiu.ai-video-studio.tgbot.plist"
PY_BIN="$PROJECT_ROOT/.venv/bin/python"
BOT_SCRIPT="$PROJECT_ROOT/scripts/publish/telegram-approval-bot.py"
mkdir -p "$LOG_DIR"

# macOS TCC blocks launchd agents from accessing ~/Desktop or ~/Documents without FDA.
is_tcc_protected_dir() {
  case "$PROJECT_ROOT" in
    "$HOME/Desktop"*|"$HOME/Documents"*|"$HOME/Downloads"*) return 0 ;;
    *) return 1 ;;
  esac
}

stop_bot() {
  if [[ -f "$PLIST_PATH" ]]; then
    launchctl bootout "gui/$(id -u)" "$PLIST_PATH" 2>/dev/null || launchctl unload "$PLIST_PATH" 2>/dev/null || true
  fi
  if [[ -f "$LEGACY_PLIST" ]]; then
    launchctl unload "$LEGACY_PLIST" 2>/dev/null || true
    rm -f "$LEGACY_PLIST"
  fi
  if [[ -f "$PID_FILE" ]]; then
    OLD_PID="$(cat "$PID_FILE" 2>/dev/null || true)"
    if [[ -n "$OLD_PID" ]] && kill -0 "$OLD_PID" 2>/dev/null; then
      kill "$OLD_PID" 2>/dev/null || true
    fi
    rm -f "$PID_FILE"
  fi
  # Only kill processes matching THIS project's bot script
  for pid in $(pgrep -f "$BOT_SCRIPT --serve" 2>/dev/null || true); do
    kill "$pid" 2>/dev/null || true
  done
  sleep 1
}

build_runtime_path() {
  local extra=""
  if [[ -d "$HOME/.nvm/versions/node" ]]; then
    local latest_nvm
    latest_nvm="$(ls -1d "$HOME/.nvm/versions/node/"*/bin 2>/dev/null | sort -V | tail -n 1 || true)"
    [[ -n "$latest_nvm" ]] && extra="${latest_nvm}:"
  fi
  echo "${extra}${HOME}/.gemini/antigravity/bin:/opt/homebrew/bin:/usr/local/bin:/usr/bin:/bin:/usr/sbin:/sbin"
}

start_via_launchagent() {
  local rt_path
  rt_path="$(build_runtime_path)"
  mkdir -p "$HOME/Library/LaunchAgents"
  cat > "$PLIST_PATH" <<EOF
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0">
<dict>
  <key>Label</key>
  <string>${LABEL}</string>
  <key>ProgramArguments</key>
  <array>
    <string>${PY_BIN}</string>
    <string>-u</string>
    <string>${BOT_SCRIPT}</string>
    <string>--serve</string>
    <string>--mode</string>
    <string>polling</string>
  </array>
  <key>WorkingDirectory</key>
  <string>${PROJECT_ROOT}</string>
  <key>EnvironmentVariables</key>
  <dict>
    <key>PATH</key>
    <string>${rt_path}</string>
    <key>PYTHONUTF8</key>
    <string>1</string>
  </dict>
  <key>RunAtLoad</key>
  <true/>
  <key>KeepAlive</key>
  <true/>
  <key>StandardOutPath</key>
  <string>${LOG_DIR}/tgbot.stdout.log</string>
  <key>StandardErrorPath</key>
  <string>${LOG_DIR}/tgbot.stderr.log</string>
</dict>
</plist>
EOF
  : > "$LOG_DIR/tgbot.stdout.log"
  : > "$LOG_DIR/tgbot.stderr.log"
  launchctl bootstrap "gui/$(id -u)" "$PLIST_PATH" 2>/dev/null || launchctl load -w "$PLIST_PATH"
  sleep 2
  local pid
  pid="$(pgrep -f "$BOT_SCRIPT --serve" | head -n 1 || true)"
  if [[ -n "$pid" ]]; then
    echo "$pid" > "$PID_FILE"
    echo "✅ 已安裝 macOS LaunchAgent 開機自動常駐（PID: ${pid}，重開機也會自動啟動！）"
    echo "--- 目前狀態 ---"
    tail -n 10 "$LOG_DIR/tgbot.stdout.log" || true
  else
    echo "❌ LaunchAgent 啟動失敗，錯誤日誌："
    tail -n 20 "$LOG_DIR/tgbot.stderr.log" || true
    exit 1
  fi
}

start_via_nohup() {
  rm -f "$PLIST_PATH" 2>/dev/null || true
  : > "$LOG_DIR/tgbot.stdout.log"
  : > "$LOG_DIR/tgbot.stderr.log"
  cd "$PROJECT_ROOT"
  PATH="$(build_runtime_path)" nohup "$PY_BIN" -u "$BOT_SCRIPT" --serve --mode polling \
    >> "$LOG_DIR/tgbot.stdout.log" 2>> "$LOG_DIR/tgbot.stderr.log" </dev/null &
  local new_pid=$!
  echo "$new_pid" > "$PID_FILE"
  sleep 2
  if kill -0 "$new_pid" 2>/dev/null; then
    echo "✅ Telegram 監聽機器人已在背景成功啟動！（PID: ${new_pid}，關掉終端機視窗也會繼續跑）"
    echo "ℹ️ 提示：因專案位於 macOS 保護目錄（Desktop/Documents），本次使用背景常駐模式；"
    echo "   若新 Mac 放在 ~/WorkingHard（非 Desktop），本腳本會自動啟用「重開機免手動」原生 LaunchAgent！"
    echo "--- 目前狀態 ---"
    tail -n 10 "$LOG_DIR/tgbot.stdout.log" || true
  else
    echo "❌ 啟動失敗，錯誤日誌："
    tail -n 20 "$LOG_DIR/tgbot.stderr.log" || true
    exit 1
  fi
}

case "$ACTION" in
  install|start|restart)
    stop_bot
    if is_tcc_protected_dir; then
      start_via_nohup
    else
      start_via_launchagent
    fi
    ;;
  stop)
    stop_bot
    echo "🛑 已停止本機 Telegram 監聽機器人。"
    ;;
  uninstall)
    stop_bot
    rm -f "$PLIST_PATH" "$LEGACY_PLIST"
    echo "🗑️ 已停用並移除開機自動啟動設定。"
    ;;
  status)
    pid="$(pgrep -f "$BOT_SCRIPT --serve" | head -n 1 || true)"
    if [[ -n "$pid" ]]; then
      mode="nohup 背景常駐"
      [[ -f "$PLIST_PATH" ]] && mode="macOS LaunchAgent（開機自動啟動）"
      echo "🟢 運行中（PID: ${pid}｜模式：${mode}）"
    else
      echo "🔴 未運行（執行 npm run mac:deploy 或 bash scripts/macos/manage-mac-bot.sh start 啟動）"
    fi
    ;;
  logs)
    echo "=== stdout (最近 30 行) ==="
    tail -n 30 "$LOG_DIR/tgbot.stdout.log" 2>/dev/null || echo "（尚無輸出）"
    echo "=== stderr (最近 20 行) ==="
    tail -n 20 "$LOG_DIR/tgbot.stderr.log" 2>/dev/null || echo "（無錯誤）"
    ;;
  *)
    echo "Usage: $0 {install|start|restart|stop|status|logs|uninstall}"
    exit 1
    ;;
esac
