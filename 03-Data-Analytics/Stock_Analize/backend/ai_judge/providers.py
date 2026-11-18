"""
LLM 供應者：Claude / OpenAI(Codex) / Gemini

預設走「本機 CLI」：呼叫你電腦上已登入的 claude / codex / gemini 指令，使用訂閱額度，不需要 API key。
（API 模式仍保留，但只有明確設定 <NAME>_MODE=api 才會啟用。）

環境變數（皆可選，見 .env.ai.example）：
  AI_PANEL                 要啟用的成員，預設 claude,openai,gemini（codex 可當 openai 的別名）
  AI_CLI_PATH              CLI 不在常見路徑時，額外的搜尋路徑（冒號分隔）
  CLAUDE_CLI_MODEL / OPENAI_CLI_MODEL / GEMINI_CLI_MODEL   指定 CLI 使用的模型（留空用 CLI 預設）
  CLAUDE_CLI_CMD / CODEX_CLI_CMD / GEMINI_CLI_CMD          完全自訂指令，{prompt} 會被替換；
                           指令裡沒有 {prompt} 時，提示詞改從標準輸入（stdin）送進去
  AI_CLI_STDIN             1 = 強制用 stdin 傳提示詞（Windows 預設就是）
  AI_TIMEOUT_SECONDS       單一模型單輪逾時，預設 240 秒
"""

import asyncio
import json
import os
import re
import shlex
import shutil
import subprocess
import sys
import tempfile
import time
from abc import ABC, abstractmethod
from typing import Any, Dict, List, Optional, Tuple

import httpx

DEFAULT_TIMEOUT = float(os.getenv("AI_TIMEOUT_SECONDS", "240"))


class ProviderUnavailable(Exception):
    pass


def extract_json(text: str) -> Dict[str, Any]:
    """從模型輸出抽出判斷 JSON。

    CLI 有時會把提示詞或過程訊息一起印出，所以掃描所有完整的 JSON 物件，
    優先回傳「最後一個含 direction 欄位」的那個。
    """
    if not text:
        raise ValueError("模型回傳空白")
    text = re.sub(r"```(?:json)?", "", text)
    found: List[Dict[str, Any]] = []
    i, n = 0, len(text)
    while i < n:
        start = text.find("{", i)
        if start < 0:
            break
        depth, in_str, esc, end = 0, False, False, -1
        for j in range(start, n):
            ch = text[j]
            if in_str:
                if esc:
                    esc = False
                elif ch == "\\":
                    esc = True
                elif ch == '"':
                    in_str = False
                continue
            if ch == '"':
                in_str = True
            elif ch == "{":
                depth += 1
            elif ch == "}":
                depth -= 1
                if depth == 0:
                    end = j
                    break
        if end < 0:
            break
        try:
            obj = json.loads(text[start:end + 1])
            if isinstance(obj, dict):
                found.append(obj)
            i = end + 1
        except json.JSONDecodeError:
            i = start + 1
    if not found:
        raise ValueError(f"找不到 JSON：{text[:200]}")
    with_dir = [o for o in found if "direction" in o]
    return (with_dir or found)[-1]


class LLMProvider(ABC):
    name: str = "base"
    model: str = ""
    mode: str = "api"

    @abstractmethod
    async def complete(self, system: str, user: str) -> str:
        ...

    async def complete_json(self, system: str, user: str) -> Tuple[Dict[str, Any], int]:
        t0 = time.monotonic()
        raw = await asyncio.wait_for(self.complete(system, user), timeout=DEFAULT_TIMEOUT)
        return extract_json(raw), int((time.monotonic() - t0) * 1000)

    def describe(self) -> Dict[str, str]:
        return {"provider": self.name, "mode": self.mode, "model": self.model}


# ---------------------------------------------------------------- API 模式

class ClaudeAPI(LLMProvider):
    name, mode = "claude", "api"

    def __init__(self, api_key: str, model: Optional[str] = None):
        self.api_key = api_key
        self.model = model or os.getenv("CLAUDE_MODEL", "claude-sonnet-4-5")

    async def complete(self, system: str, user: str) -> str:
        async with httpx.AsyncClient(timeout=DEFAULT_TIMEOUT) as c:
            r = await c.post(
                "https://api.anthropic.com/v1/messages",
                headers={"x-api-key": self.api_key, "anthropic-version": "2023-06-01",
                         "content-type": "application/json"},
                json={"model": self.model, "max_tokens": 2000, "system": system,
                      "messages": [{"role": "user", "content": user}]},
            )
            r.raise_for_status()
            data = r.json()
            return "".join(b.get("text", "") for b in data.get("content", []) if b.get("type") == "text")


class OpenAIAPI(LLMProvider):
    """OpenAI（Codex 系列同一套 API）；OPENAI_BASE_URL 可指向任何 OpenAI 相容端點"""
    name, mode = "openai", "api"

    def __init__(self, api_key: str, model: Optional[str] = None, base_url: Optional[str] = None):
        self.api_key = api_key
        self.model = model or os.getenv("OPENAI_MODEL", "gpt-5-mini")
        self.base_url = (base_url or os.getenv("OPENAI_BASE_URL", "https://api.openai.com/v1")).rstrip("/")

    async def complete(self, system: str, user: str) -> str:
        async with httpx.AsyncClient(timeout=DEFAULT_TIMEOUT) as c:
            r = await c.post(
                f"{self.base_url}/chat/completions",
                headers={"Authorization": f"Bearer {self.api_key}"},
                json={"model": self.model,
                      "messages": [{"role": "system", "content": system},
                                   {"role": "user", "content": user}],
                      "response_format": {"type": "json_object"}},
            )
            r.raise_for_status()
            return r.json()["choices"][0]["message"]["content"]


class GeminiAPI(LLMProvider):
    name, mode = "gemini", "api"

    def __init__(self, api_key: str, model: Optional[str] = None):
        self.api_key = api_key
        self.model = model or os.getenv("GEMINI_MODEL", "gemini-2.5-flash")

    async def complete(self, system: str, user: str) -> str:
        url = f"https://generativelanguage.googleapis.com/v1beta/models/{self.model}:generateContent"
        async with httpx.AsyncClient(timeout=DEFAULT_TIMEOUT) as c:
            r = await c.post(
                url,
                headers={"x-goog-api-key": self.api_key},
                json={"systemInstruction": {"parts": [{"text": system}]},
                      "contents": [{"role": "user", "parts": [{"text": user}]}],
                      "generationConfig": {"responseMimeType": "application/json"}},
            )
            r.raise_for_status()
            parts = r.json()["candidates"][0]["content"]["parts"]
            return "".join(p.get("text", "") for p in parts)


# ---------------------------------------------------------------- CLI 模式

# 背景服務（排程、launchd）常常拿不到互動式 shell 的 PATH，這裡補上常見的安裝位置
IS_WINDOWS = os.name == "nt"
_EXTRA_PATHS = [
    "~/.local/bin", "~/.claude/local", "~/.npm-global/bin", "~/.bun/bin", "~/.volta/bin",
    "/opt/homebrew/bin", "/usr/local/bin",
]
if IS_WINDOWS:
    # npm 全域安裝（claude / codex）、Claude 原生安裝、Antigravity CLI 常見位置
    _EXTRA_PATHS = [
        "~/.local/bin", "~/AppData/Roaming/npm", "~/AppData/Local/Programs/Antigravity/bin",
        "~/AppData/Local/Programs/agy", "~/AppData/Local/agy/bin", "~/.antigravity/bin",
        "C:/Program Files/nodejs",
    ]


def _cli_path() -> str:
    extra = [p for p in os.getenv("AI_CLI_PATH", "").split(os.pathsep) if p]
    nvm = os.path.expanduser("~/.nvm/versions/node")
    if os.path.isdir(nvm):
        extra += [os.path.join(nvm, v, "bin") for v in sorted(os.listdir(nvm), reverse=True)]
    parts = extra + [os.path.expanduser(p) for p in _EXTRA_PATHS] + os.getenv("PATH", "").split(os.pathsep)
    seen, out = set(), []
    for p in parts:
        if p and p not in seen:
            seen.add(p)
            out.append(p)
    return os.pathsep.join(out)


def find_cli(cmd: str) -> Optional[str]:
    return shutil.which(cmd, path=_cli_path())


class CLIProvider(LLMProvider):
    """呼叫本機已登入的 CLI（走訂閱額度）；系統提示併入使用者提示一起送出"""
    mode = "cli"

    def __init__(self, name: str, cmd: List[str], model: str = "cli-default", strip_env: Tuple[str, ...] = (),
                 extra_env: Optional[Dict[str, str]] = None):
        self.name = name
        self.cmd = cmd
        self.model = model
        self.strip_env = strip_env
        self.extra_env = extra_env or {}

    def _env(self) -> Dict[str, str]:
        env = dict(os.environ)
        env["PATH"] = _cli_path()
        env.setdefault("NO_COLOR", "1")
        # 移除 API key，確保 CLI 使用你登入的訂閱帳號，而不是改走 API 計費
        for k in self.strip_env:
            env.pop(k, None)
        env.update(self.extra_env)
        return env

    def build_argv(self, prompt: str) -> Tuple[List[str], Optional[str]]:
        """回傳 (指令, 要從 stdin 送進去的文字)；指令裡沒有 {prompt} 就改走 stdin"""
        if "{prompt}" in self.cmd:
            return [prompt if a == "{prompt}" else a for a in self.cmd], None
        return list(self.cmd), prompt

    def _run(self, argv: List[str], stdin_text: Optional[str], cwd: str) -> subprocess.CompletedProcess:
        return subprocess.run(
            argv, cwd=cwd, env=self._env(),
            input=stdin_text.encode("utf-8") if stdin_text is not None else None,
            stdin=None if stdin_text is not None else subprocess.DEVNULL,
            stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=DEFAULT_TIMEOUT,
            creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0),
        )

    async def complete(self, system: str, user: str) -> str:
        prompt = f"{system}\n\n{user}"
        argv, stdin_text = self.build_argv(prompt)
        exe = find_cli(argv[0])
        if not exe:
            raise ProviderUnavailable(f"{self.name}: 找不到指令 {argv[0]}")
        argv[0] = exe
        # 在空的暫存資料夾執行，避免 CLI 讀到專案檔案或對資料夾動手。
        # 用執行緒跑 subprocess：Windows / 任何 event loop 都能用（asyncio 子程序在部分 Windows loop 不支援）
        with tempfile.TemporaryDirectory(prefix="ai_judge_") as cwd:
            try:
                proc = await asyncio.to_thread(self._run, argv, stdin_text, cwd)
            except subprocess.TimeoutExpired:
                raise asyncio.TimeoutError(f"{self.name} 超過 {DEFAULT_TIMEOUT:.0f} 秒")
        out, err = proc.stdout or b"", proc.stderr or b""
        if proc.returncode != 0:
            msg = (err or out).decode("utf-8", errors="ignore").strip()[-400:]
            raise RuntimeError(f"{os.path.basename(exe)} exit {proc.returncode}: {msg}")
        return out.decode("utf-8", errors="ignore")


# 預設 CLI 指令：只問答、不給工具權限、不動檔案
# Mac / Linux：提示詞直接放在參數裡（{prompt}）
CLI_ARGV_DEFAULTS = {
    "claude": "claude -p {prompt} --output-format text --max-turns 1",
    "openai": "codex exec --skip-git-repo-check --sandbox read-only --color never {prompt}",
    # Google 已於 2026-06-18 停止個人帳號使用 Gemini CLI，改由 Antigravity CLI（agy）接手；
    # 找得到 agy 就用 agy，否則才退回舊的 gemini 指令（企業 / Vertex 帳號仍可用）
    "gemini": "agy -p {prompt} --sandbox --output-format text",
}
# Windows：命令列長度有限（cmd 約 8 千字），而且 npm 安裝的 CLI 是 .cmd 會經過 cmd.exe 轉換參數，
# 長提示詞（含 K 線、籌碼、新聞）一定要改從 stdin 送
CLI_STDIN_DEFAULTS = {
    "claude": "claude -p --output-format text --max-turns 1",
    "openai": "codex exec --skip-git-repo-check --sandbox read-only --color never -",
    "gemini": 'agy -p "Follow the instructions given on standard input." --input-format text --sandbox --output-format text',
}
CLI_ENV = {"claude": "CLAUDE_CLI_CMD", "openai": "CODEX_CLI_CMD", "gemini": "GEMINI_CLI_CMD"}
CLI_FALLBACK = {"gemini": "gemini -p {prompt}"}
CLI_STDIN_FALLBACK = {"gemini": 'gemini -p "Follow the instructions given on standard input."'}


def use_stdin() -> bool:
    v = os.getenv("AI_CLI_STDIN", "").strip().lower()
    if v in ("1", "true", "yes"):
        return True
    if v in ("0", "false", "no"):
        return False
    return IS_WINDOWS


def _split(cmd: str) -> List[str]:
    return shlex.split(cmd, posix=True)


CLI_MODEL_FLAG = {"claude": "--model", "openai": "-m", "gemini": "--model"}
API_KEYS = {
    "claude": "ANTHROPIC_API_KEY",
    "openai": "OPENAI_API_KEY",
    "gemini": "GEMINI_API_KEY",
}
STRIP_ENV = {
    "claude": ("ANTHROPIC_API_KEY", "ANTHROPIC_AUTH_TOKEN"),
    "openai": ("OPENAI_API_KEY",),
    "gemini": ("GEMINI_API_KEY", "GOOGLE_API_KEY"),
}
# Gemini CLI 預設不在「未信任」資料夾執行；我們每次都在空的暫存資料夾跑，信任它是安全的
EXTRA_ENV = {
    "gemini": {"GEMINI_CLI_TRUST_WORKSPACE": "true"},
}
API_CLASSES = {"claude": ClaudeAPI, "openai": OpenAIAPI, "gemini": GeminiAPI}


def _make(name: str) -> LLMProvider:
    """預設一律走本機 CLI；只有明確設定 <NAME>_MODE=api 才會用 API key"""
    env_cmd = CLI_ENV[name]
    stdin = use_stdin()
    default_cmd = (CLI_STDIN_DEFAULTS if stdin else CLI_ARGV_DEFAULTS)[name]
    cmd = _split(os.getenv(env_cmd, default_cmd))
    if env_cmd not in os.environ and not find_cli(cmd[0]) and name in CLI_FALLBACK:
        cmd = _split((CLI_STDIN_FALLBACK if stdin else CLI_FALLBACK)[name])
    mode = os.getenv(f"{name.upper()}_MODE", "cli").strip().lower() or "cli"
    if mode == "api":
        key = os.getenv(API_KEYS[name], "").strip()
        if not key:
            raise ProviderUnavailable(f"{name}: 設定為 api 模式但缺少 {API_KEYS[name]}")
        return API_CLASSES[name](key)
    if not find_cli(cmd[0]):
        raise ProviderUnavailable(f"{name}: 找不到 {cmd[0]} 指令（請先安裝並登入；或用 AI_CLI_PATH 指定安裝路徑）")
    model = os.getenv(f"{name.upper()}_CLI_MODEL", "").strip()
    if model and env_cmd not in os.environ:
        flag = "-m" if cmd[0] == "gemini" else CLI_MODEL_FLAG[name]
        # codex 的 "-"（讀 stdin）必須留在最後
        if cmd and cmd[-1] == "-":
            cmd[-1:-1] = [flag, model]
        else:
            cmd += [flag, model]
    return CLIProvider(name, cmd, model=model or f"{cmd[0]} 預設模型", strip_env=STRIP_ENV[name],
                       extra_env=EXTRA_ENV.get(name))


def build_providers_from_env() -> Tuple[List[LLMProvider], List[str]]:
    """依環境變數建立評審團成員；回傳 (可用成員, 不可用原因)"""
    names = [n.strip().lower() for n in os.getenv("AI_PANEL", "claude,openai,gemini").split(",") if n.strip()]
    providers, skipped = [], []
    for n in names:
        if n == "codex":
            n = "openai"
        if n not in API_CLASSES:
            skipped.append(f"{n}: 不支援")
            continue
        try:
            providers.append(_make(n))
        except ProviderUnavailable as e:
            skipped.append(str(e))
    return providers, skipped
