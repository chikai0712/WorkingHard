#!/usr/bin/env bash
# ==============================================================================
# Restore private credentials archive onto the NEW Mac with chmod 600.
#
# Usage:
#   bash scripts/macos/unpack-credentials.sh ~/Desktop/ai-video-studio-secrets.tar.gz.enc
#   bash scripts/macos/unpack-credentials.sh ~/Desktop/ai-video-studio-secrets.tar.gz
# ==============================================================================
set -euo pipefail

ARCHIVE="${1:-}"
SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
PROJECT_ROOT="$(cd "$SCRIPT_DIR/../.." && pwd)"

if [[ -z "$ARCHIVE" ]]; then
  for cand in \
    "$HOME/Desktop/ai-video-studio-secrets.tar.gz.enc" \
    "$HOME/Desktop/ai-video-studio-secrets.tar.gz" \
    "$HOME/Downloads/ai-video-studio-secrets.tar.gz.enc" \
    "$HOME/Downloads/ai-video-studio-secrets.tar.gz"; do
    if [[ -f "$cand" ]]; then
      ARCHIVE="$cand"
      break
    fi
  done
fi

if [[ -z "$ARCHIVE" || ! -f "$ARCHIVE" ]]; then
  echo "❌ 找不到憑證打包檔！請指定路徑，例如："
  echo "   bash scripts/macos/unpack-credentials.sh ~/Desktop/ai-video-studio-secrets.tar.gz.enc"
  exit 1
fi

mkdir -p "$PROJECT_ROOT/.auth"
cd "$PROJECT_ROOT"

if [[ "$ARCHIVE" == *.enc ]]; then
  echo "🔓 正在解密並還原憑證（請輸入在舊 Mac 設定的密碼）..."
  openssl enc -d -aes-256-cbc -pbkdf2 -in "$ARCHIVE" | tar -xzf -
else
  echo "📦 正在解壓還原憑證：$ARCHIVE"
  tar -xzf "$ARCHIVE"
fi

chmod 600 "$PROJECT_ROOT/.env.local" 2>/dev/null || true
chmod 600 "$PROJECT_ROOT/.auth/"*.json 2>/dev/null || true

echo "✅ 憑證與偏好設定已還原至 $PROJECT_ROOT（權限已鎖定為 600）！"
echo "🗑️ 確認正常上線後，建議刪除桌面的 $ARCHIVE 以策安全。"
