#!/usr/bin/env python3
"""Unit tests for daily-ai-topics angle rules, update-youtube-title, and Telegram bot title buttons."""
from __future__ import annotations

import importlib.util
import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

PUBLISH_DIR = Path(__file__).resolve().parent
if str(PUBLISH_DIR) not in sys.path:
    sys.path.insert(0, str(PUBLISH_DIR))


def load_module(name: str, filename: str):
    spec = importlib.util.spec_from_file_location(name, PUBLISH_DIR / filename)
    mod = importlib.util.module_from_spec(spec)
    assert spec and spec.loader
    spec.loader.exec_module(mod)
    return mod


daily_topics = load_module("daily_ai_topics", "daily-ai-topics.py")
title_tool = load_module("update_youtube_title", "update-youtube-title.py")
tg_bot = load_module("telegram_approval_bot", "telegram-approval-bot.py")


class TestDailyTopicAngles(unittest.TestCase):
    def test_extract_tool_name_and_clean_angle_for_muse_video_2(self):
        raw = "【即時新聞】Meta(META)緊咬Google發布全新AI模型！Muse Video 2生成影片長達30秒"
        tool = daily_topics.extract_tool_name(raw)
        self.assertEqual(tool, "Muse Video 2")
        angle = daily_topics.suggest_angle(raw, 0)
        self.assertIn("Muse Video 2", angle)
        for bad in ("先震撼", "後冷靜", "三盆冷水"):
            self.assertNotIn(bad, angle)

    def test_all_templates_and_rules_avoid_banned_jargon(self):
        samples = [
            "OpenAI Skydive 語音操控電腦正式發表",
            "Google AI Plus 台灣大學生免費送 1 年",
            "ChatGPT 隱私外洩資安設定更新",
            "Claude Code 自動化工作流實測",
            "NotebookLM 語音筆記功能升級",
            "全新 AI 繪圖工具上線",
            "神秘新產品上市",
        ]
        for idx, s in enumerate(samples):
            angle = daily_topics.suggest_angle(s, idx)
            for bad in ("先震撼", "後冷靜", "三盆冷水"):
                self.assertNotIn(bad, angle, f"Unexpected jargon in {angle}")


class TestTitleTool(unittest.TestCase):
    def test_lint_title_flags_bad_and_accepts_good(self):
        bad = "不用碰滑鼠鍵盤！OpenAI Skydive 講話操控整台電腦快 26 倍，真人動容實測＋先潑三盆冷水【中英雙語字幕】"
        warns = title_tool.lint_title(bad)
        self.assertTrue(any("三盆冷水" in w for w in warns))
        self.assertTrue(any("開頭不是工具名" in w for w in warns))
        self.assertTrue(any("偏長" in w for w in warns))

        good = "Meta Muse Video 2 教學：30 秒有聲 AI 影片設定、小技巧與隱私提醒"
        self.assertEqual(title_tool.lint_title(good), [])

    def test_replace_pack_primary_title_v2_and_legacy(self):
        v2_md = "# Pack\n\n## 🎯 主標題（自動上架）\n\n`舊標題`\n\n## 📝 影片簡介\n內容\n"
        out, ok = title_tool.replace_pack_primary_title(v2_md, "Meta Muse Video 2 教學：設定與技巧")
        self.assertTrue(ok)
        self.assertIn("`Meta Muse Video 2 教學：設定與技巧`", out)
        self.assertIn("## 📝 影片簡介\n內容", out)

        legacy_md = "## 1. 標題\n1. **主標題（推薦）** `舊的 legacy 標題`\n2. **備選** `另一個`\n"
        out2, ok2 = title_tool.replace_pack_primary_title(legacy_md, "ChatGPT 隱私設定教學：必關 6 個開關")
        self.assertTrue(ok2)
        self.assertIn("`ChatGPT 隱私設定教學：必關 6 個開關`", out2)
        self.assertIn("`另一個`", out2)

    def test_update_youtube_video_title_preserves_metadata_and_dry_run(self):
        fake_yt = mock.MagicMock()
        fake_yt.videos.return_value.list.return_value.execute.return_value = {
            "items": [
                {
                    "id": "abc123",
                    "snippet": {
                        "title": "舊標題",
                        "description": "保留簡介",
                        "categoryId": "28",
                        "tags": ["AI", "Muse"],
                        "defaultLanguage": "zh-Hant",
                        "defaultAudioLanguage": "zh-TW",
                    },
                }
            ]
        }

        res_dry = title_tool.update_youtube_video_title(fake_yt, "abc123", "Meta Muse 教學", dry_run=True)
        self.assertTrue(res_dry["dry_run"])
        self.assertEqual(res_dry["old_title"], "舊標題")
        self.assertEqual(res_dry["new_title"], "Meta Muse 教學")
        fake_yt.videos.return_value.update.assert_not_called()

        res_live = title_tool.update_youtube_video_title(fake_yt, "abc123", "Meta Muse 教學", dry_run=False)
        self.assertFalse(res_live["dry_run"])
        fake_yt.videos.return_value.update.assert_called_once()
        call_kwargs = fake_yt.videos.return_value.update.call_args.kwargs
        self.assertEqual(call_kwargs["part"], "snippet")
        sent_snippet = call_kwargs["body"]["snippet"]
        self.assertEqual(sent_snippet["title"], "Meta Muse 教學")
        self.assertEqual(sent_snippet["description"], "保留簡介")
        self.assertEqual(sent_snippet["tags"], ["AI", "Muse"])
        self.assertEqual(sent_snippet["categoryId"], "28")

    def test_update_local_episode_title_syncs_all_files(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            ep_dir = root / "episodes" / "ep99-demo"
            ep_dir.mkdir(parents=True)
            ep_json = ep_dir / "episode.json"
            pack_md = ep_dir / "YOUTUBE_PUBLISH_PACK.md"
            jobs_json = root / ".auth" / "pending-jobs.json"
            jobs_json.parent.mkdir(parents=True)

            ep_json.write_text(json.dumps({"id": "ep99-demo", "title": "舊標題"}, ensure_ascii=False), encoding="utf-8")
            pack_md.write_text("## 🎯 主標題\n\n`舊標題`\n", encoding="utf-8")
            jobs_json.write_text(
                json.dumps({"job1": {"episode_id": "ep99-demo", "status": "pending", "title": "舊標題"}}, ensure_ascii=False),
                encoding="utf-8",
            )

            with mock.patch.object(title_tool, "PROJECT_ROOT", root):
                res = title_tool.update_local_episode_title("ep99-demo", "Gemini 隱私設定教學：必關 6 個開關", jobs_file=jobs_json)

            self.assertEqual(res["new_title"], "Gemini 隱私設定教學：必關 6 個開關")
            self.assertTrue(res["publish_pack_updated"])
            self.assertEqual(res["pending_jobs_updated"], 1)
            self.assertEqual(json.loads(ep_json.read_text(encoding="utf-8"))["title"], "Gemini 隱私設定教學：必關 6 個開關")
            self.assertIn("`Gemini 隱私設定教學：必關 6 個開關`", pack_md.read_text(encoding="utf-8"))
            self.assertEqual(json.loads(jobs_json.read_text(encoding="utf-8"))["job1"]["title"], "Gemini 隱私設定教學：必關 6 個開關")


class TestTelegramTitleButton(unittest.TestCase):
    def test_approval_keyboard_has_edit_title_button(self):
        kb = tg_bot.approval_keyboard("job123", False, False)
        callbacks = [btn["callback_data"] for row in kb["inline_keyboard"] for btn in row]
        self.assertIn("edt:job123", callbacks)


if __name__ == "__main__":
    unittest.main()
