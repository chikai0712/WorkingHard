"""
本機 CLI 供應者（用假的 CLI 腳本測試，不會真的呼叫 AI）
"""

import asyncio
import os
import stat
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from ai_judge.providers import CLIProvider, build_providers_from_env  # noqa: E402

FAKE = """#!/bin/sh
# 印出雜訊 + 回報是否看得到 API key + 目前目錄是否為暫存夾
echo "Loaded cached credentials."
KEY="${ANTHROPIC_API_KEY:-none}${OPENAI_API_KEY:-none}${GEMINI_API_KEY:-none}"
case "$PWD" in *ai_judge_*) TMP=yes;; *) TMP=no;; esac
echo "{\\"direction\\": \\"long\\", \\"confidence\\": 0.7, \\"action\\": \\"buy\\", \\"reasons\\": [\\"$KEY|$TMP|$1\\"]}"
"""


def _install(tmp_path, names=("claude", "codex", "gemini")):
    for n in names:
        p = tmp_path / n
        p.write_text(FAKE)
        p.chmod(p.stat().st_mode | stat.S_IEXEC)


def test_defaults_to_cli_even_with_api_keys(tmp_path, monkeypatch):
    _install(tmp_path)
    monkeypatch.setenv("AI_CLI_PATH", str(tmp_path))
    monkeypatch.setenv("PATH", "/usr/bin:/bin")
    for k in ("ANTHROPIC_API_KEY", "OPENAI_API_KEY", "GEMINI_API_KEY"):
        monkeypatch.setenv(k, "sk-should-not-be-used")
    for k in ("CLAUDE_MODE", "OPENAI_MODE", "GEMINI_MODE", "AI_PANEL"):
        monkeypatch.delenv(k, raising=False)
    ps, skipped = build_providers_from_env()
    assert [p.mode for p in ps] == ["cli", "cli", "cli"] and not skipped


def test_cli_strips_keys_and_runs_in_tempdir(tmp_path, monkeypatch):
    _install(tmp_path, ("claude",))
    monkeypatch.setenv("AI_CLI_PATH", str(tmp_path))
    monkeypatch.setenv("ANTHROPIC_API_KEY", "sk-secret")
    p = CLIProvider("claude", ["claude", "-p"], strip_env=("ANTHROPIC_API_KEY",))
    data, _ = asyncio.run(p.complete_json("sys", "user"))
    key_part, in_tmp, arg = data["reasons"][0].split("|")
    assert "sk-secret" not in key_part and in_tmp == "yes" and arg == "-p"


def test_missing_cli_reported(tmp_path, monkeypatch):
    monkeypatch.setenv("AI_CLI_PATH", str(tmp_path))
    monkeypatch.setenv("PATH", str(tmp_path))
    monkeypatch.setenv("AI_PANEL", "gemini")
    monkeypatch.delenv("GEMINI_MODE", raising=False)
    import ai_judge.providers as pv
    monkeypatch.setattr(pv, "_EXTRA_PATHS", [])
    ps, skipped = build_providers_from_env()
    assert not ps and "找不到 gemini" in skipped[0]


def test_gemini_prefers_agy_then_falls_back(tmp_path, monkeypatch):
    import ai_judge.providers as pv
    monkeypatch.setattr(pv, "_EXTRA_PATHS", [])
    monkeypatch.setenv("AI_CLI_PATH", str(tmp_path))
    monkeypatch.setenv("PATH", str(tmp_path))
    monkeypatch.setenv("AI_PANEL", "gemini")
    for k in ("GEMINI_MODE", "GEMINI_CLI_CMD", "GEMINI_CLI_MODEL"):
        monkeypatch.delenv(k, raising=False)
    _install(tmp_path, ("gemini",))
    ps, _ = build_providers_from_env()
    assert ps[0].cmd[0] == "gemini"
    _install(tmp_path, ("agy",))
    ps, _ = build_providers_from_env()
    assert ps[0].cmd[0] == "agy" and "--sandbox" in ps[0].cmd


FAKE_STDIN = """#!/bin/sh
# 從 stdin 讀提示詞，回報有沒有收到標記、參數個數
IN=$(cat)
case "$IN" in *MARKER_OK*) G=yes;; *) G=no;; esac
echo "{\\"direction\\": \\"long\\", \\"confidence\\": 0.7, \\"action\\": \\"buy\\", \\"reasons\\": [\\"$G|$#\\"]}"
"""


def test_prompt_via_stdin_when_no_placeholder(tmp_path, monkeypatch):
    p = tmp_path / "claude"
    p.write_text(FAKE_STDIN)
    p.chmod(p.stat().st_mode | stat.S_IEXEC)
    monkeypatch.setenv("AI_CLI_PATH", str(tmp_path))
    prov = CLIProvider("claude", ["claude", "-p"])
    long_user = ("長資料 \"引號\" & | <> " * 2000) + "MARKER_OK"
    data, _ = asyncio.run(prov.complete_json("sys", long_user))
    assert data["reasons"][0] == "yes|1"   # 提示詞走 stdin，參數只有 -p


def test_windows_style_stdin_defaults(tmp_path, monkeypatch):
    import ai_judge.providers as pv
    monkeypatch.setattr(pv, "_EXTRA_PATHS", [])
    _install(tmp_path, ("claude", "codex", "agy"))
    monkeypatch.setenv("AI_CLI_PATH", str(tmp_path))
    monkeypatch.setenv("PATH", str(tmp_path))
    monkeypatch.setenv("AI_CLI_STDIN", "1")
    monkeypatch.setenv("OPENAI_CLI_MODEL", "gpt-5")
    for k in ("AI_PANEL", "CLAUDE_CLI_CMD", "CODEX_CLI_CMD", "GEMINI_CLI_CMD",
              "CLAUDE_MODE", "OPENAI_MODE", "GEMINI_MODE", "CLAUDE_CLI_MODEL", "GEMINI_CLI_MODEL"):
        monkeypatch.delenv(k, raising=False)
    ps, skipped = build_providers_from_env()
    assert not skipped
    cmds = {p.name: p.cmd for p in ps}
    assert all("{prompt}" not in c for c in cmds.values())
    assert cmds["openai"][-1] == "-" and cmds["openai"][-3:-1] == ["-m", "gpt-5"]
    assert cmds["gemini"][0] == "agy" and "--input-format" in cmds["gemini"]
