#!/usr/bin/env bash
set -euo pipefail

# One-command Cloudflare Tunnel + Telegram Approval Webhook launcher
# Prerequisite: brew install cloudflared

SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
PROJECT_ROOT="$(cd "$SCRIPT_DIR/../.." && pwd)"
cd "$PROJECT_ROOT"

if [[ ! -f .env.local ]]; then
  echo "❌ 找不到 .env.local，請先填入設定值。"
  exit 1
fi

set -a
source .env.local
set +a

PORT="${TELEGRAM_WEBHOOK_PORT:-8787}"
PYTHON_BIN=".venv/bin/python"
if [[ ! -x "$PYTHON_BIN" ]]; then
  PYTHON_BIN="python3"
fi

if ! command -v cloudflared >/dev/null 2>&1; then
  echo "⚠️ 尚未安裝 cloudflared，請先執行：brew install cloudflared"
  echo "💡 或者暫時改用免 Tunnel 模式：npm run publish:bot:polling"
  exit 1
fi

# Start local webhook receiver in background
"$PYTHON_BIN" scripts/publish/telegram-approval-bot.py --serve --mode webhook &
BOT_PID=$!
trap 'kill $BOT_PID 2>/dev/null || true' EXIT

if [[ -n "${CLOUDFLARE_TUNNEL_URL:-}" ]]; then
  echo "🔗 使用固定 Cloudflare Named Tunnel：$CLOUDFLARE_TUNNEL_URL"
  "$PYTHON_BIN" scripts/publish/telegram-approval-bot.py --set-webhook "$CLOUDFLARE_TUNNEL_URL"
  wait $BOT_PID
else
  echo "🚇 啟動 Cloudflare Quick Tunnel 轉發至 http://127.0.0.1:${PORT} ..."
  LOG_FILE="$(mktemp)"
  cloudflared tunnel --url "http://127.0.0.1:${PORT}" --no-autoupdate >"$LOG_FILE" 2>&1 &
  CF_PID=$!
  trap 'kill $BOT_PID $CF_PID 2>/dev/null || true; rm -f "$LOG_FILE"' EXIT

  TUNNEL_URL=""
  for _ in $(seq 30); do
    TUNNEL_URL="$(grep -Eo 'https://[a-zA-Z0-9-]+\.trycloudflare\.com' "$LOG_FILE" | head -n 1 || true)"
    if [[ -n "$TUNNEL_URL" ]]; then
      break
    fi
    sleep 1
  done

  if [[ -z "$TUNNEL_URL" ]]; then
    echo "❌ 無法取得 Cloudflare Tunnel 網址，請檢查 Log：$LOG_FILE"
    cat "$LOG_FILE"
    exit 1
  fi

  echo "✅ Cloudflare Tunnel 已建立：$TUNNEL_URL"
  "$PYTHON_BIN" scripts/publish/telegram-approval-bot.py --set-webhook "$TUNNEL_URL"
  echo "📱 現在只要執行 npm run publish:review 即可在 Telegram 點按鈕核准並自動上架 YouTube + Threads！"
  wait $BOT_PID
fi
