#!/bin/bash
# =========================================================
#  股市分析系統：一鍵啟動（在 Finder 點兩下即可）
#  啟動後端 + 前端，自動開瀏覽器到 AI 評審團頁
#  關閉這個視窗或按 Ctrl+C 就會停止全部服務
# =========================================================

ROOT="$(cd "$(dirname "$0")" && pwd)"
cd "$ROOT" || exit 1
LOG="$ROOT/logs"
mkdir -p "$LOG"
BACKEND_PORT=8000
FRONTEND_PORT=5173

# 讓雙擊開啟時也找得到 Homebrew、nvm、claude / codex / agy
export PATH="$HOME/.local/bin:/opt/homebrew/bin:/usr/local/bin:$PATH"
export NVM_DIR="$HOME/.nvm"
[ -s "$NVM_DIR/nvm.sh" ] && . "$NVM_DIR/nvm.sh" >/dev/null 2>&1
export MPLCONFIGDIR=/tmp/mpl_cache && mkdir -p /tmp/mpl_cache

say()  { printf "\033[1;36m▶ %s\033[0m\n" "$*"; }
ok()   { printf "\033[1;32m✓ %s\033[0m\n" "$*"; }
fail() { printf "\033[1;31m✗ %s\033[0m\n" "$*"; echo; read -n 1 -s -r -p "按任意鍵關閉視窗…"; exit 1; }

# ---------- 停掉上一次沒關乾淨的服務（只停這個專案的）----------
stop_port() {
  for pid in $(lsof -tiTCP:"$1" -sTCP:LISTEN 2>/dev/null); do
    cwd=$(lsof -a -p "$pid" -d cwd -Fn 2>/dev/null | sed -n 's/^n//p')
    case "$cwd" in
      "$ROOT"*) kill "$pid" 2>/dev/null && echo "  停掉舊的服務（port $1，PID $pid）";;
      *) [ -n "$pid" ] && fail "port $1 被其他程式占用（PID $pid，$cwd），請先關閉它";;
    esac
  done
}
stop_workers() {
  for pid in $(pgrep -f "python.* -m workers\." 2>/dev/null); do
    cwd=$(lsof -a -p "$pid" -d cwd -Fn 2>/dev/null | sed -n 's/^n//p')
    case "$cwd" in "$ROOT"*) kill "$pid" 2>/dev/null && echo "  停掉舊的 worker（PID $pid）";; esac
  done
}
say "檢查舊的服務"
stop_port $BACKEND_PORT
stop_port $FRONTEND_PORT
stop_workers
sleep 1

# ---------- 後端環境 ----------
cd "$ROOT/backend"
if [ ! -x ".venv/bin/python" ]; then
  say "第一次執行：建立 Python 環境"
  PY=""
  for v in python3.12 python3.13 python3.11 python3.10; do command -v $v >/dev/null && PY=$v && break; done
  [ -z "$PY" ] && fail "找不到 Python 3.10～3.13，請先執行：brew install python@3.12"
  $PY -m venv .venv || fail "建立 Python 環境失敗"
fi
source .venv/bin/activate
if [ ! -f .venv/.deps_ok ] || [ requirements.txt -nt .venv/.deps_ok ]; then
  say "安裝 / 更新後端套件（第一次約 1～2 分鐘）"
  pip install -q -r requirements.txt httpx || fail "後端套件安裝失敗，訊息在上方"
  touch .venv/.deps_ok
fi
if [ ! -f .env ]; then
  [ -f .env.example ] && cp .env.example .env || touch .env
fi
if ! grep -q "^AI_PANEL" .env && [ -f .env.ai.example ]; then
  printf "\n" >> .env && cat .env.ai.example >> .env && ok "已把 AI 評審團設定加入 backend/.env"
fi

# ---------- 前端環境 ----------
cd "$ROOT/frontend"
command -v npm >/dev/null || fail "找不到 npm，請先到 nodejs.org 安裝 Node.js LTS"
if [ ! -d node_modules ] || [ package.json -nt node_modules ]; then
  say "安裝前端套件（第一次約 1 分鐘）"
  npm install --no-audit --no-fund --loglevel=error || fail "前端套件安裝失敗，訊息在上方"
  touch node_modules
fi

# ---------- 啟動 ----------
cleanup() {
  echo; say "停止服務…"
  [ -n "$FRONT_PID" ] && kill "$FRONT_PID" 2>/dev/null
  [ -n "$BACK_PID" ] && kill "$BACK_PID" 2>/dev/null
  [ -n "$TAIL_PID" ] && kill "$TAIL_PID" 2>/dev/null
  for p in $WORKER_LOOPS; do kill "$p" 2>/dev/null; done
  stop_workers >/dev/null 2>&1
  stop_port $FRONTEND_PORT >/dev/null 2>&1
  rm -f "$LOG/backend.pid" "$LOG/frontend.pid"
  ok "已全部停止"
  exit 0
}
trap cleanup INT TERM HUP

say "啟動後端（http://localhost:$BACKEND_PORT）"
cd "$ROOT/backend"
python main.py > "$LOG/backend.log" 2>&1 &
BACK_PID=$!; echo $BACK_PID > "$LOG/backend.pid"

say "啟動前端（http://localhost:$FRONTEND_PORT）"
cd "$ROOT/frontend"
npx vite --port $FRONTEND_PORT --strictPort > "$LOG/frontend.log" 2>&1 &
FRONT_PID=$!; echo $FRONT_PID > "$LOG/frontend.pid"

printf "  等待後端就緒"
for i in $(seq 1 60); do
  curl -s "http://localhost:$BACKEND_PORT/health" >/dev/null && break
  kill -0 $BACK_PID 2>/dev/null || { echo; tail -30 "$LOG/backend.log"; fail "後端啟動失敗（完整紀錄 logs/backend.log）"; }
  printf "."; sleep 1
done
echo; ok "後端已就緒"

for i in $(seq 1 30); do
  curl -s "http://localhost:$FRONTEND_PORT" >/dev/null && break
  kill -0 $FRONT_PID 2>/dev/null || { tail -20 "$LOG/frontend.log"; fail "前端啟動失敗（完整紀錄 logs/frontend.log）"; }
  sleep 1
done
ok "前端已就緒"

# ---------- 各功能獨立程式（一個掛掉會自己重啟，不影響其他）----------
WORKERS="${WORKERS:-crawler news analysis judge}"
WORKER_LOOPS=""
start_worker() {
  (
    trap 'kill $child 2>/dev/null; exit 0' TERM INT HUP
    while true; do
      python -m workers.$1 >> "$LOG/$1.out" 2>&1 &
      child=$!
      wait $child
      echo "$(date '+%F %T') workers.$1 結束（代碼 $?），30 秒後重新啟動" >> "$LOG/$1.out"
      sleep 30
    done
  ) &
  WORKER_LOOPS="$WORKER_LOOPS $!"
}
cd "$ROOT/backend"
for w in $WORKERS; do
  start_worker "$w"
  ok "已啟動 $w（紀錄 logs/$w.log）"
done

# 籌碼資料庫是空的就先回補一次（背景執行，不擋開網頁）
CHIPS_DAYS=$(curl -s "http://localhost:$BACKEND_PORT/api/market/chips?days=1" | python -c "import sys,json;print(len(json.load(sys.stdin).get('daily',[])))" 2>/dev/null)
if [ "$CHIPS_DAYS" = "0" ]; then
  say "第一次執行：背景回補大盤籌碼約 30 天"
  curl -s -X POST "http://localhost:$BACKEND_PORT/api/market/chips/update" > "$LOG/chips_init.log" 2>&1 &
fi

AI_STATUS=$(curl -s "http://localhost:$BACKEND_PORT/api/ai/providers" | python -c "
import sys,json
d=json.load(sys.stdin)
print('、'.join(p['provider'] for p in d.get('active',[])) or '無')
for u in d.get('unavailable',[]): print('  ✗ '+u)" 2>/dev/null)

open "http://localhost:$FRONTEND_PORT/ai"

echo
echo "═════════════════════════════════════════════════════"
ok "系統已啟動，瀏覽器已開啟 AI 評審團頁"
echo "  前端：      http://localhost:$FRONTEND_PORT/ai"
echo "  後端 API：  http://localhost:$BACKEND_PORT/docs"
echo "  AI 評審：   $AI_STATUS"
echo "  背景功能：  $WORKERS（狀態看 http://localhost:$FRONTEND_PORT/system）"
echo "  紀錄檔：    logs/backend.log、logs/<功能>.log"
echo
printf "\033[1;33m  要停止：關閉這個視窗，或按 Ctrl+C\033[0m\n"
echo "═════════════════════════════════════════════════════"
echo "（以下是後端即時紀錄）"
tail -n 0 -f "$LOG/backend.log" &
TAIL_PID=$!
wait $BACK_PID
echo; printf "\033[1;31m後端已結束，最後紀錄：\033[0m\n"; tail -20 "$LOG/backend.log"
cleanup
