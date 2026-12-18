#!/usr/bin/env bash
set -euo pipefail
SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
bash "$SCRIPT_DIR/bootstrap-mac-pipeline.sh"
echo ""
read -r -p "按 Enter 鍵關閉視窗..."
