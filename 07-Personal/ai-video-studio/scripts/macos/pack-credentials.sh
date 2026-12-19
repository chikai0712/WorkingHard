#!/usr/bin/env bash
# ==============================================================================
# Pack private credentials & preferences from the OLD Mac for safe transfer
# to the NEW Mac (NEVER committed to Git!).
#
# Usage:
#   bash scripts/macos/pack-credentials.sh            # AES-256 encrypted (.tar.gz.enc)
#   bash scripts/macos/pack-credentials.sh --plain    # unencrypted .tar.gz (for AirDrop)
# ==============================================================================
set -euo pipefail

PLAIN=0
for arg in "$@"; do
  [[ "$arg" == "--plain" ]] && PLAIN=1
done

SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
PROJECT_ROOT="$(cd "$SCRIPT_DIR/../.." && pwd)"
cd "$PROJECT_ROOT"

ITEMS=()
for rel in \
  ".env.local" \
  ".auth/google-client-secret.json" \
  ".auth/google-drive-token.json" \
  ".auth/google-youtube-token.json" \
  ".auth/google-youtube_manage-token.json" \
  ".auth/topic-preferences.json" \
  ".auth/pinned-topics.json" \
  ".auth/topic-batches.json" \
  ".auth/agent-state.json"; do
  if [[ -f "$PROJECT_ROOT/$rel" ]]; then
    ITEMS+=("$rel")
  fi
done

if [[ "${#ITEMS[@]}" -eq 0 ]]; then
  echo "❌ 找不到任何可打包的私密憑證檔（.env.local / .auth/*.json）。"
  exit 1
fi

echo "📦 即將打包以下 ${#ITEMS[@]} 個本機憑證與偏好檔（不含影片檔與暫存檔）："
for it in "${ITEMS[@]}"; do
  echo "   - $it"
done

OUT_PLAIN="$HOME/Desktop/ai-video-studio-secrets.tar.gz"
OUT_ENC="$HOME/Desktop/ai-video-studio-secrets.tar.gz.enc"

if [[ "$PLAIN" -eq 1 ]]; then
  tar -czf "$OUT_PLAIN" "${ITEMS[@]}"
  chmod 600 "$OUT_PLAIN"
  echo ""
  echo "✅ 已產出憑證打包檔：$OUT_PLAIN"
  echo "👉 請用 AirDrop 或隨身碟傳到新 Mac 的桌面，用完後記得刪除兩邊桌面的打包檔！"
else
  echo ""
  echo "🔐 請設定一組搬家解壓密碼（到新 Mac 還原時會輸入同一組密碼）："
  tar -czf - "${ITEMS[@]}" | openssl enc -aes-256-cbc -salt -pbkdf2 -out "$OUT_ENC"
  chmod 600 "$OUT_ENC"
  echo ""
  echo "✅ 已產出 AES-256 加密憑證檔：$OUT_ENC"
  echo "👉 請用 AirDrop、隨身碟或雲端傳到新 Mac 的桌面，再到新 Mac 雙擊「2-還原憑證並啟動開機流程.command」即可自動還原！"
fi
