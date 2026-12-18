#!/usr/bin/env bash
# ==============================================================================
# AI 條條通 — New Mac Credentials Restore, Health Check & Auto-Start Bootstrap
#
# Steps:
#   1. Auto-unpack ~/Desktop/ai-video-studio-secrets.tar.gz(.enc) if .env.local missing
#   2. Verify required secret files (.env.local + Google OAuth JSONs)
#   3. Run live health checks: YouTube, Threads, Facebook, B-Roll API, AI Engines
#   4. Configure macOS auto-start background Telegram Bot:
#        - Uses native LaunchAgent (true boot auto-start + KeepAlive) when repo is
#          outside macOS TCC-protected ~/Desktop / ~/Documents
#        - Falls back to detached nohup launcher when inside ~/Desktop (avoids TCC EPERM)
#   5. Send a live "✅ 新 Mac 上線就緒" test notification to Telegram!
# ==============================================================================
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
PROJECT_ROOT="$(cd "$SCRIPT_DIR/../.." && pwd)"
WORKSPACE_ROOT="$(cd "$PROJECT_ROOT/../.." && pwd)"

if [[ -x "/opt/homebrew/bin/brew" ]]; then
  eval "$(/opt/homebrew/bin/brew shellenv)"
elif [[ -x "/usr/local/bin/brew" ]]; then
  eval "$(/usr/local/bin/brew shellenv)"
fi

cd "$PROJECT_ROOT"

echo "============================================================"
echo "🚀 AI 條條通 — 新 Mac 憑證還原、連線健檢與開機自動啟動"
echo "   專案路徑：$PROJECT_ROOT"
echo "============================================================"

# 0. Ensure setup-mac.sh was run
if [[ ! -x "$PROJECT_ROOT/.venv/bin/python" ]] || [[ ! -d "$PROJECT_ROOT/node_modules" ]]; then
  echo "⚙️ 偵測到環境尚未安裝，先自動執行 setup-mac.sh..."
  bash "$SCRIPT_DIR/setup-mac.sh"
fi

# 1. Auto-unpack secrets archive if present & .env.local missing
if [[ ! -f "$PROJECT_ROOT/.env.local" ]]; then
  for cand in \
    "$HOME/Desktop/ai-video-studio-secrets.tar.gz.enc" \
    "$HOME/Desktop/ai-video-studio-secrets.tar.gz" \
    "$HOME/Downloads/ai-video-studio-secrets.tar.gz.enc" \
    "$HOME/Downloads/ai-video-studio-secrets.tar.gz"; do
    if [[ -f "$cand" ]]; then
      echo ""
      echo "🔐 偵測到憑證打包檔：$cand"
      bash "$SCRIPT_DIR/unpack-credentials.sh" "$cand"
      break
    fi
  done
fi

# 2. Verify required private files
echo ""
echo "🔑 [1/4] 檢查私密憑證檔..."
MISSING=0
for f in \
  ".env.local" \
  ".auth/google-client-secret.json" \
  ".auth/google-drive-token.json" \
  ".auth/google-youtube-token.json"; do
  if [[ -f "$PROJECT_ROOT/$f" ]]; then
    chmod 600 "$PROJECT_ROOT/$f" 2>/dev/null || true
    echo "   ✅ $f"
  else
    echo "   ❌ 缺少：$f"
    MISSING=1
  fi
done
if [[ "$MISSING" -eq 1 ]]; then
  echo ""
  echo "⛔ 請先在舊 Mac 執行：bash scripts/macos/pack-credentials.sh"
  echo "   將產出的 ai-video-studio-secrets.tar.gz.enc 傳到這台 Mac 的桌面後，再重跑本腳本！"
  exit 1
fi

# 3. Live health checks across all connected services
echo ""
echo "🩺 [2/4] 驗證各平台帳號與 AI 引擎連線..."
PY="$PROJECT_ROOT/.venv/bin/python"

echo "   ▶ YouTube 頻道檢查："
"$PY" "$PROJECT_ROOT/scripts/publish/upload-youtube.py" --whoami || echo "   ⚠️ YouTube 驗證失敗，可跑 npm run auth:youtube 重新登入"

echo "   ▶ Threads 帳號檢查："
"$PY" "$PROJECT_ROOT/scripts/publish/post-threads.py" --whoami || echo "   ⚠️ Threads 驗證失敗，請確認 .env.local 的 THREADS_ACCESS_TOKEN"

echo "   ▶ Facebook 粉專檢查："
"$PY" "$PROJECT_ROOT/scripts/publish/post-facebook.py" --whoami || echo "   ⚠️ Facebook 驗證失敗，可跑 npm run auth:facebook 重新綁定"

echo "   ▶ B-Roll 實拍 API 檢查："
"$PY" "$PROJECT_ROOT/scripts/fetch-broll-clips.py" --check || true

echo "   ▶ AI 產片雙引擎檢查（Antigravity + Claude Code）："
"$PY" "$PROJECT_ROOT/scripts/publish/agent_engine.py" --check || true

# 4. Install auto-start background Telegram Bot
echo ""
echo "📡 [3/4] 設定並啟動背景 Telegram 監聽機器人..."
bash "$SCRIPT_DIR/manage-mac-bot.sh" install

# 5. Send live Telegram online notification
echo ""
echo "📱 [4/4] 傳送上線測試訊息到你的手機 Telegram..."
HOST_NAME="$(scutil --get ComputerName 2>/dev/null || hostname)"
"$PY" -c "
import json, sys, urllib.request
sys.path.insert(0, '$PROJECT_ROOT/scripts/publish')
from common import load_env_local, require_env
env = load_env_local()
tok = require_env(env, 'TELEGRAM_BOT_TOKEN')
cid = require_env(env, 'TELEGRAM_ALLOWED_CHAT_ID')
msg = (
    '🍎✅ <b>AI 條條通 新 Mac 影音工廠上線就緒！</b>\n\n'
    '💻 主機：${HOST_NAME}\n'
    '📂 路徑：<code>${PROJECT_ROOT}</code>\n'
    '📡 背景監聽：已啟動（支援每日選題、審片核准四平台連發、退回重修）\n\n'
    '⚠️ 提醒：請記得停掉舊 Mac 的背景機器人（<code>npm run mac:bot:stop</code>），避免兩台同時搶收 Telegram 按鈕！'
)
req = urllib.request.Request(
    f'https://api.telegram.org/bot{tok}/sendMessage',
    data=json.dumps({'chat_id': cid, 'text': msg, 'parse_mode': 'HTML'}).encode(),
    headers={'Content-Type': 'application/json'},
    method='POST',
)
with urllib.request.urlopen(req, timeout=20) as r:
    res = json.loads(r.read().decode())
print('✅ Telegram 上線通知已發送！' if res.get('ok') else f'⚠️ 發送異常：{res}')
"

echo ""
echo "============================================================"
echo "🎉 新 Mac 部署與開機自動啟動全部完成！"
echo "   查看狀態：npm run mac:bot:status"
echo "   查看日誌：npm run mac:bot:logs"
echo "   停止服務：npm run mac:bot:stop"
echo "   ⚠️ 記得在「舊 Mac」執行 npm run mac:bot:stop 避免搶單！"
echo "============================================================"
