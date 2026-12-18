#!/usr/bin/env bash
# ==============================================================================
# AI 條條通 — New Mac One-Click Environment Installer & Model Downloader
#
# Installs all required tools & runtimes on a fresh macOS (Apple Silicon / Intel):
#   1. Homebrew (if missing)
#   2. Git, Node.js (v24 / LTS), Python 3.11, FFmpeg, Cloudflared
#   3. Optional: Claude Code CLI (@anthropic-ai/claude-code) for fallback engine
#   4. Python `.venv` (Google Drive / YouTube / Threads / FB / Telegram / QA)
#   5. Apple Silicon `.venv-mlx` + pre-download Qwen3-TTS-12Hz-1.7B-Base-8bit (~2GB)
#   6. Node dependencies (`npm install`), Remotion headless Chrome, `npm run typecheck`
#
# Usage:
#   bash scripts/macos/setup-mac.sh
#   bash scripts/macos/setup-mac.sh --skip-model-download   # skip 2GB TTS pre-fetch
# ==============================================================================
set -euo pipefail

SKIP_MODEL=0
for arg in "$@"; do
  case "$arg" in
    --skip-model-download) SKIP_MODEL=1 ;;
  esac
done

SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
PROJECT_ROOT="$(cd "$SCRIPT_DIR/../.." && pwd)"
WORKSPACE_ROOT="$(cd "$PROJECT_ROOT/../.." && pwd)"
ARCH="$(uname -m)"

echo "============================================================"
echo "🍎 AI 條條通 — macOS 一鍵環境安裝與模型下載"
echo "   專案路徑：$PROJECT_ROOT"
echo "   晶片架構：$ARCH"
echo "============================================================"

# 0. Ensure Homebrew PATH is loaded
if [[ -x "/opt/homebrew/bin/brew" ]]; then
  eval "$(/opt/homebrew/bin/brew shellenv)"
elif [[ -x "/usr/local/bin/brew" ]]; then
  eval "$(/usr/local/bin/brew shellenv)"
fi

# 1. Install Homebrew if missing
if ! command -v brew >/dev/null 2>&1; then
  echo ""
  echo "🍺 [1/6] 未偵測到 Homebrew，開始安裝..."
  /bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"
  if [[ -x "/opt/homebrew/bin/brew" ]]; then
    eval "$(/opt/homebrew/bin/brew shellenv)"
  elif [[ -x "/usr/local/bin/brew" ]]; then
    eval "$(/usr/local/bin/brew shellenv)"
  fi
else
  echo "✅ [1/6] Homebrew 已安裝：$(brew --version | head -n 1)"
fi

# 2. Install system packages (git, node, python@3.11, ffmpeg, cloudflared)
echo ""
echo "📦 [2/6] 檢查並安裝系統必備套件（git / node / python@3.11 / ffmpeg / cloudflared）..."
for pkg in git ffmpeg cloudflared; do
  if brew list "$pkg" >/dev/null 2>&1 || command -v "$pkg" >/dev/null 2>&1; then
    echo "   ✓ $pkg 已安裝"
  else
    echo "   ⬇ 安裝 $pkg..."
    brew install "$pkg"
  fi
done

# Node.js >= 20 (prefer node@24 or current brew node)
NEED_NODE=1
if command -v node >/dev/null 2>&1; then
  NODE_MAJOR="$(node -v | sed -E 's/^v([0-9]+).*/\1/')"
  if [[ "$NODE_MAJOR" -ge 20 ]]; then
    echo "   ✓ Node.js $(node -v) 已安裝"
    NEED_NODE=0
  fi
fi
if [[ "$NEED_NODE" -eq 1 ]]; then
  echo "   ⬇ 安裝 Node.js..."
  brew install node
fi

# Python 3.11+ (avoid macOS system Python 3.9 deprecation warnings)
PY_SYS=""
for cand in "$(brew --prefix)/bin/python3.11" "$(brew --prefix)/bin/python3.12" "$(brew --prefix)/bin/python3"; do
  if [[ -x "$cand" ]]; then
    PY_SYS="$cand"
    break
  fi
done
if [[ -z "$PY_SYS" ]]; then
  echo "   ⬇ 安裝 python@3.11..."
  brew install python@3.11
  PY_SYS="$(brew --prefix)/bin/python3.11"
fi
echo "   ✓ 使用 Python：$PY_SYS ($("$PY_SYS" --version))"

# Optional: Google Chrome check (for Playwright / capture-evidence.mjs)
if [[ -d "/Applications/Google Chrome.app" ]]; then
  echo "   ✓ Google Chrome 已安裝"
else
  echo "   ℹ️ 未偵測到 Google Chrome（若要實拍登入頁面，建議執行：brew install --cask google-chrome）"
fi

# Optional: Claude Code CLI (fallback engine)
if command -v claude >/dev/null 2>&1; then
  echo "   ✓ Claude Code CLI 已安裝：$(claude --version 2>/dev/null | head -n 1 || true)"
else
  echo "   ⬇ 安裝 Claude Code CLI（備援產片引擎）..."
  npm install -g @anthropic-ai/claude-code || echo "   ⚠️ Claude Code CLI 安裝失敗（不影響主流程，之後可手動跑 npm install -g @anthropic-ai/claude-code）"
fi

# 3. Create main Python virtualenv `.venv`
echo ""
echo "🐍 [3/6] 建立主要 Python 虛擬環境（.venv）..."
cd "$PROJECT_ROOT"
if [[ ! -x "$PROJECT_ROOT/.venv/bin/python" ]]; then
  "$PY_SYS" -m venv "$PROJECT_ROOT/.venv"
fi
"$PROJECT_ROOT/.venv/bin/python" -m pip install --upgrade pip -q
"$PROJECT_ROOT/.venv/bin/pip" install -q \
  google-api-python-client \
  google-auth-oauthlib \
  google-auth-httplib2 \
  requests \
  zhconv \
  soundfile \
  edge-tts \
  numpy
echo "   ✅ .venv 依賴全部就緒"

# 4. Create Apple Silicon MLX virtualenv `.venv-mlx` + pre-download Qwen3-TTS model
echo ""
if [[ "$ARCH" == "arm64" ]]; then
  echo "🎙️ [4/6] 偵測到 Apple Silicon ($ARCH)！建立 MLX 鎖定聲線環境（.venv-mlx）..."
  if [[ ! -x "$PROJECT_ROOT/.venv-mlx/bin/python" ]]; then
    "$PY_SYS" -m venv "$PROJECT_ROOT/.venv-mlx"
  fi
  "$PROJECT_ROOT/.venv-mlx/bin/python" -m pip install --upgrade pip -q
  "$PROJECT_ROOT/.venv-mlx/bin/pip" install -q \
    mlx-audio \
    soundfile \
    numpy \
    scipy \
    transformers \
    zhconv
  echo "   ✅ .venv-mlx 套件安裝完成"

  if [[ "$SKIP_MODEL" -eq 0 ]]; then
    echo "   ⬇ 預先下載本機配音模型 mlx-community/Qwen3-TTS-12Hz-1.7B-Base-8bit（約 2GB，首次較久，之後秒開）..."
    "$PROJECT_ROOT/.venv-mlx/bin/python" -c "
from mlx_audio.tts.utils import load_model
m = load_model('mlx-community/Qwen3-TTS-12Hz-1.7B-Base-8bit')
print('✅ Qwen3-TTS MLX 模型下載並載入驗證成功！')
"
  else
    echo "   ⏭ 已依 --skip-model-download 略過預下載模型（首次配音時會自動下載）"
  fi
else
  echo "ℹ️ [4/6] 非 Apple Silicon ($ARCH)，略過 MLX；將自動使用免費 Edge Neural TTS (zh-TW-YunJheNeural)"
fi

# 5. Install Node / Remotion dependencies & headless browser
echo ""
echo "🎬 [5/6] 安裝 Remotion 影片引擎與瀏覽器元件..."
npm install
npx remotion browser ensure || true
npm run typecheck
echo "   ✅ Remotion 編譯與型別檢查 0 錯誤！"

# 6. Verify Skill folder & shared audio assets
echo ""
echo "🔍 [6/6] 檢查共享素材與 Antigravity Skill..."
for asset in "public/voices/anchor.wav" "public/sfx/whoosh.mp3" "public/sfx/pop.mp3" "public/sfx/ding.mp3" "public/branding/logo-transparent-1024x1024.png"; do
  if [[ -f "$PROJECT_ROOT/$asset" ]]; then
    echo "   ✓ $asset"
  else
    echo "   ⚠️ 缺少素材：$asset"
  fi
done
if [[ -f "$WORKSPACE_ROOT/.agents/skills/ai-video-production/SKILL.md" ]]; then
  echo "   ✓ Antigravity Skill 已就緒（$WORKSPACE_ROOT/.agents/skills/ai-video-production/SKILL.md）"
else
  echo "   ⚠️ 找不到 $WORKSPACE_ROOT/.agents/skills/ai-video-production/SKILL.md（請確認是用完整 WorkingHard repo clone！）"
fi

echo ""
echo "============================================================"
echo "🎉 新 Mac 環境安裝與模型下載全部完成！"
echo ""
echo "👉 下一步："
echo "   1. 把舊 Mac 打包的憑證檔（ai-video-studio-secrets.tar.gz.enc）傳到這台 Mac 的桌面"
echo "   2. 雙擊「2-還原憑證並啟動開機流程.command」"
echo "      或執行：bash scripts/macos/bootstrap-mac-pipeline.sh"
echo "============================================================"
