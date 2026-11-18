#!/bin/bash
# 停止股市分析系統（後端 + 前端）
ROOT="$(cd "$(dirname "$0")" && pwd)"
for port in 8000 5173; do
  for pid in $(lsof -tiTCP:$port -sTCP:LISTEN 2>/dev/null); do
    cwd=$(lsof -a -p "$pid" -d cwd -Fn 2>/dev/null | sed -n 's/^n//p')
    case "$cwd" in "$ROOT"*) kill "$pid" && echo "已停止 port $port（PID $pid）";; esac
  done
done
# 背景功能（workers）與它們的自動重啟迴圈
for pid in $(pgrep -f "workers\." 2>/dev/null); do
  cwd=$(lsof -a -p "$pid" -d cwd -Fn 2>/dev/null | sed -n 's/^n//p')
  case "$cwd" in "$ROOT"*) kill "$pid" 2>/dev/null && echo "已停止 worker（PID $pid）";; esac
done
pkill -f "一鍵啟動.command" 2>/dev/null
rm -f "$ROOT/logs/backend.pid" "$ROOT/logs/frontend.pid"
echo "✓ 完成"
sleep 2
