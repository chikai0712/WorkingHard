#!/usr/bin/env python3
"""
股市分析系統：跨平台啟動器（Windows / Mac 都能用，只用 Python 標準函式庫）

    python launcher.py          安裝/更新套件 → 啟動後端、前端、各功能 worker → 開瀏覽器
    python launcher.py stop     停掉上一次啟動的全部程式
    python launcher.py status   看目前誰在跑

Windows 請直接點兩下「一鍵啟動.bat」，它會先準備好 Python 環境再呼叫這支程式。

設計重點：
  - 每個功能（後端、前端、crawler、news、analysis、judge、capital）都是獨立程式，
    任何一個掛掉，30 秒後自動重啟，不影響其他。
  - 啟動前會停掉「上一次由啟動器開的程式」（記在 logs/launcher_pids.json），
    不會去動別的專案。
  - 環境變數 WORKERS 可自訂要跑哪些功能，例如 WORKERS=news,analysis
"""

import json
import os
import shutil
import signal
import subprocess
import sys
import threading
import time
import urllib.request
import webbrowser
from datetime import datetime

ROOT = os.path.dirname(os.path.abspath(__file__))
BACKEND = os.path.join(ROOT, "backend")
FRONTEND = os.path.join(ROOT, "frontend")
LOG = os.path.join(ROOT, "logs")
PIDFILE = os.path.join(LOG, "launcher_pids.json")
IS_WIN = os.name == "nt"
BACKEND_PORT = int(os.getenv("BACKEND_PORT", "8000"))
FRONTEND_PORT = int(os.getenv("FRONTEND_PORT", "5173"))
RESTART_WAIT = int(os.getenv("RESTART_SECONDS", "30"))
DEFAULT_WORKERS = "crawler,news,analysis,judge" + (",capital" if IS_WIN else "")
WORKERS = [w.strip() for w in os.getenv("WORKERS", DEFAULT_WORKERS).replace(" ", ",").split(",") if w.strip()]
PY = sys.executable

if IS_WIN:
    os.system("")  # 讓 Windows 主控台吃 ANSI 顏色
    try:
        sys.stdout.reconfigure(encoding="utf-8")
        sys.stderr.reconfigure(encoding="utf-8")
    except Exception:
        pass


def say(m):
    print(f"\033[1;36m▶ {m}\033[0m", flush=True)


def ok(m):
    print(f"\033[1;32m✓ {m}\033[0m", flush=True)


def warn(m):
    print(f"\033[1;33m! {m}\033[0m", flush=True)


def fail(m):
    print(f"\033[1;31m✗ {m}\033[0m", flush=True)
    if IS_WIN:
        input("按 Enter 關閉視窗…")
    sys.exit(1)


def child_env():
    env = dict(os.environ)
    env["PYTHONUTF8"] = "1"            # Windows 中文主控台（cp950）不會因為中文/符號當掉
    env["PYTHONIOENCODING"] = "utf-8"
    env["PYTHONUNBUFFERED"] = "1"
    env.setdefault("MPLCONFIGDIR", os.path.join(LOG, ".mpl_cache"))
    env.setdefault("WEB_RUN_SCHEDULER", "false")   # 排程交給各 worker，後端只負責網頁/API
    if IS_WIN:
        extra = [os.path.expanduser(p) for p in ("~/.local/bin", "~/AppData/Roaming/npm")]
        env["PATH"] = os.pathsep.join(extra + [env.get("PATH", "")])
    return env


# ---------------------------------------------------------------- 程序管理

def kill_tree(pid: int):
    try:
        if IS_WIN:
            subprocess.run(["taskkill", "/PID", str(pid), "/T", "/F"],
                           stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        else:
            try:
                os.killpg(pid, signal.SIGTERM)
            except Exception:
                os.kill(pid, signal.SIGTERM)
    except Exception:
        pass


def pid_alive(pid: int) -> bool:
    if IS_WIN:
        r = subprocess.run(["tasklist", "/FI", f"PID eq {pid}", "/NH"], capture_output=True, text=True,
                           encoding="utf-8", errors="ignore")
        return str(pid) in r.stdout
    try:
        os.kill(pid, 0)
        return True
    except OSError:
        return False


def port_owner(port: int):
    """回傳 (pid, 程式名稱) 或 None"""
    try:
        if IS_WIN:
            r = subprocess.run(["netstat", "-ano", "-p", "TCP"], capture_output=True, text=True,
                               encoding="utf-8", errors="ignore")
            for line in r.stdout.splitlines():
                parts = line.split()
                if len(parts) >= 5 and parts[3].upper() == "LISTENING" and parts[1].endswith(f":{port}"):
                    pid = int(parts[4])
                    t = subprocess.run(["tasklist", "/FI", f"PID eq {pid}", "/FO", "CSV", "/NH"],
                                       capture_output=True, text=True, encoding="utf-8", errors="ignore")
                    name = t.stdout.strip().split(",")[0].strip('"') if t.stdout.strip() else "?"
                    return pid, name
        else:
            r = subprocess.run(["lsof", "-tiTCP:%d" % port, "-sTCP:LISTEN"], capture_output=True, text=True)
            if r.stdout.strip():
                pid = int(r.stdout.split()[0])
                return pid, "?"
    except Exception:
        pass
    return None


def stop_previous(verbose=True) -> int:
    n = 0
    try:
        with open(PIDFILE, encoding="utf-8") as f:
            old = json.load(f)
    except Exception:
        old = {}
    lp = old.get("launcher")
    if lp and lp != os.getpid() and pid_alive(lp):
        kill_tree(lp)
    for name, pid in (old.get("children") or {}).items():
        if pid and pid_alive(pid):
            kill_tree(pid)
            n += 1
            if verbose:
                print(f"  停掉上次的 {name}（PID {pid}）")
    try:
        os.remove(PIDFILE)
    except OSError:
        pass
    return n


class Service:
    def __init__(self, name, argv, cwd, restart=True):
        self.name, self.argv, self.cwd, self.restart = name, argv, cwd, restart
        self.proc = None
        self.next_start = 0.0
        self.restarts = 0
        self.log_path = os.path.join(LOG, f"{name}.out")

    def start(self):
        log = open(self.log_path, "ab")
        log.write(f"\n===== {datetime.now():%Y-%m-%d %H:%M:%S} 啟動 {' '.join(self.argv)} =====\n".encode("utf-8"))
        log.flush()
        kw = dict(cwd=self.cwd, env=child_env(), stdout=log, stderr=subprocess.STDOUT, stdin=subprocess.DEVNULL)
        if IS_WIN:
            kw["creationflags"] = subprocess.CREATE_NEW_PROCESS_GROUP
        else:
            kw["start_new_session"] = True
        self.proc = subprocess.Popen(self.argv, **kw)
        log.close()

    def check(self):
        if self.proc is None:
            if time.time() >= self.next_start:
                self.start()
                self.restarts += 1
                ok(f"{self.name} 已重新啟動（第 {self.restarts} 次）")
            return
        code = self.proc.poll()
        if code is None:
            return
        self.proc = None
        if self.restart:
            self.next_start = time.time() + RESTART_WAIT
            warn(f"{self.name} 結束（代碼 {code}），{RESTART_WAIT} 秒後自動重啟；紀錄 logs/{self.name}.out")

    def stop(self):
        if self.proc and self.proc.poll() is None:
            kill_tree(self.proc.pid)
        self.proc = None


def save_pids(services):
    data = {"launcher": os.getpid(), "started": datetime.now().isoformat(timespec="seconds"),
            "children": {s.name: (s.proc.pid if s.proc else None) for s in services}}
    with open(PIDFILE, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=1)


# ---------------------------------------------------------------- 安裝

def newer(a, b):
    """a 比 b 新（或 b 不存在）"""
    return not os.path.exists(b) or os.path.getmtime(a) > os.path.getmtime(b)


def ensure_backend():
    mark = os.path.join(os.path.dirname(os.path.dirname(PY)), ".deps_ok")
    reqs = [os.path.join(BACKEND, "requirements.txt")]
    if IS_WIN:
        reqs.append(os.path.join(BACKEND, "capital_api", "requirements.txt"))
    if any(newer(r, mark) for r in reqs if os.path.exists(r)):
        say("安裝 / 更新後端套件（第一次約 2～5 分鐘）")
        args = [PY, "-m", "pip", "install", "-q", "--disable-pip-version-check", "httpx"]
        for r in reqs:
            if os.path.exists(r):
                args += ["-r", r]
        if subprocess.call(args, cwd=BACKEND) != 0:
            fail("後端套件安裝失敗，訊息在上方")
        open(mark, "w").close()
    env_path = os.path.join(BACKEND, ".env")
    if not os.path.exists(env_path):
        src = os.path.join(BACKEND, ".env.example")
        shutil.copy(src, env_path) if os.path.exists(src) else open(env_path, "w").close()
        warn("已建立 backend/.env，請填入群益帳密、Telegram 設定")
    with open(env_path, encoding="utf-8", errors="ignore") as f:
        content = f.read()
    ai_example = os.path.join(BACKEND, ".env.ai.example")
    if "AI_PANEL" not in content and os.path.exists(ai_example):
        with open(ai_example, encoding="utf-8") as f, open(env_path, "a", encoding="utf-8") as g:
            g.write("\n" + f.read())
        ok("已把 AI 評審團設定加入 backend/.env")


def ensure_frontend():
    npm = shutil.which("npm")
    if not npm:
        fail("找不到 npm，請先安裝 Node.js LTS（Windows：winget install OpenJS.NodeJS.LTS）")
    nm = os.path.join(FRONTEND, "node_modules")
    stamp = os.path.join(nm, ".install_ok")
    if newer(os.path.join(FRONTEND, "package.json"), stamp):
        say("安裝前端套件（第一次約 1～2 分鐘）")
        if subprocess.call([npm, "install", "--no-audit", "--no-fund", "--loglevel=error"], cwd=FRONTEND) != 0:
            fail("前端套件安裝失敗，訊息在上方")
        open(stamp, "w").close()
    vite = os.path.join(nm, "vite", "bin", "vite.js")
    node = shutil.which("node")
    if os.path.exists(vite) and node:
        return [node, vite, "--port", str(FRONTEND_PORT), "--strictPort"]
    return [shutil.which("npx") or "npx", "vite", "--port", str(FRONTEND_PORT), "--strictPort"]


# ---------------------------------------------------------------- 主流程

def http_get(path, port=BACKEND_PORT, timeout=3):
    """依序試 IPv4、IPv6：Windows 上 Node（vite）常只聽 ::1，後端（uvicorn 0.0.0.0）只聽 IPv4"""
    err = None
    for host in ("127.0.0.1", "[::1]"):
        try:
            with urllib.request.urlopen(f"http://{host}:{port}{path}", timeout=timeout) as r:
                return r.read()
        except Exception as e:
            err = e
    raise err


def wait_http(path, port, svc, seconds):
    for _ in range(seconds):
        try:
            http_get(path, port, timeout=2)
            return True
        except Exception:
            if svc.proc is None or svc.proc.poll() is not None:
                return False
            time.sleep(1)
    return False


def tail(path, n=30):
    try:
        with open(path, encoding="utf-8", errors="ignore") as f:
            return "".join(f.readlines()[-n:])
    except Exception:
        return ""


def first_run_chips():
    try:
        d = json.loads(http_get("/api/market/chips?days=1", timeout=10))
        if not d.get("daily"):
            say("第一次執行：背景回補大盤籌碼約 30 天")
            req = urllib.request.Request(f"http://127.0.0.1:{BACKEND_PORT}/api/market/chips/update", method="POST")  # 後端只聽 IPv4
            urllib.request.urlopen(req, timeout=600).read()
    except Exception:
        pass


def ai_status():
    try:
        d = json.loads(http_get("/api/ai/providers", timeout=30))
        active = "、".join(p["provider"] for p in d.get("active", [])) or "無"
        lines = [active] + [f"    ✗ {u}" for u in d.get("unavailable", [])]
        return "\n".join(lines)
    except Exception as e:
        return f"（查詢失敗：{e}）"


def check_ports():
    for port in (BACKEND_PORT, FRONTEND_PORT):
        owner = port_owner(port)
        if owner:
            pid, name = owner
            fail(f"port {port} 被其他程式占用（PID {pid}，{name}）。\n"
                 f"  可能是舊版系統還開著，請先關掉它的視窗；或執行：taskkill /PID {pid} /F")


def main():
    os.makedirs(LOG, exist_ok=True)
    cmd = sys.argv[1] if len(sys.argv) > 1 else "start"
    if cmd == "stop":
        n = stop_previous()
        ok(f"已停止 {n} 個程式" if n else "沒有在執行的程式")
        return
    if cmd == "status":
        try:
            with open(PIDFILE, encoding="utf-8") as f:
                d = json.load(f)
            print(f"啟動時間：{d.get('started')}")
            for k, v in d.get("children", {}).items():
                print(f"  {'●' if v and pid_alive(v) else '○'} {k:10s} PID {v}")
        except Exception:
            print("沒有在執行")
        return

    say("檢查上一次的程式")
    if stop_previous():
        time.sleep(2)
    check_ports()

    ensure_backend()
    front_argv = ensure_frontend()

    services = [
        Service("backend", [PY, "main.py"], BACKEND),
        Service("frontend", front_argv, FRONTEND),
    ]
    for w in WORKERS:
        services.append(Service(w, [PY, "-m", f"workers.{w}"], BACKEND))

    stopping = threading.Event()

    def shutdown(*_):
        if stopping.is_set():
            return
        stopping.set()
        print()
        say("停止全部程式…")
        for s in services:
            s.stop()
        try:
            os.remove(PIDFILE)
        except OSError:
            pass
        ok("已全部停止")

    if hasattr(signal, "SIGBREAK"):
        signal.signal(signal.SIGBREAK, lambda *a: (shutdown(), os._exit(0)))
    if hasattr(signal, "SIGTERM"):
        signal.signal(signal.SIGTERM, lambda *a: (shutdown(), os._exit(0)))
    if hasattr(signal, "SIGHUP"):
        signal.signal(signal.SIGHUP, lambda *a: (shutdown(), os._exit(0)))

    try:
        back, front = services[0], services[1]
        say(f"啟動後端（http://localhost:{BACKEND_PORT}）")
        back.start()
        save_pids(services)
        if not wait_http("/health", BACKEND_PORT, back, 90):
            print(tail(back.log_path))
            shutdown()
            fail("後端啟動失敗（完整紀錄 logs/backend.out）")
        ok("後端已就緒")

        say(f"啟動前端（http://localhost:{FRONTEND_PORT}）")
        front.start()
        save_pids(services)
        if not wait_http("/", FRONTEND_PORT, front, 60):
            print(tail(front.log_path))
            shutdown()
            fail("前端啟動失敗（完整紀錄 logs/frontend.out）")
        ok("前端已就緒")

        for s in services[2:]:
            s.start()
            ok(f"已啟動 {s.name}（紀錄 logs/{s.name}.log）")
        save_pids(services)

        threading.Thread(target=first_run_chips, daemon=True).start()
        webbrowser.open(f"http://localhost:{FRONTEND_PORT}/ai")

        print()
        print("═" * 53)
        ok("系統已啟動，瀏覽器已開啟 AI 評審團頁")
        print(f"  前端：      http://localhost:{FRONTEND_PORT}/ai")
        print(f"  系統狀態：  http://localhost:{FRONTEND_PORT}/system")
        print(f"  後端 API：  http://localhost:{BACKEND_PORT}/docs")
        print(f"  AI 評審：   {ai_status()}")
        print(f"  背景功能：  {'、'.join(WORKERS)}（掛掉會自動重啟）")
        print(f"  紀錄檔：    logs\\<功能>.out、logs\\<功能>.log" if IS_WIN else "  紀錄檔：    logs/<功能>.out、logs/<功能>.log")
        print()
        print("\033[1;33m  要停止：關閉這個視窗，或按 Ctrl+C\033[0m")
        print("═" * 53)

        while not stopping.is_set():
            for s in services:
                s.check()
            save_pids(services)
            time.sleep(2)
    except KeyboardInterrupt:
        pass
    finally:
        shutdown()


if __name__ == "__main__":
    main()
