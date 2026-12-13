#!/usr/bin/env python3
"""Unit tests for pinned custom topics + blueprint loading in the daily Top-5 workflow."""
from __future__ import annotations

import importlib.util
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

PUBLISH_DIR = Path(__file__).resolve().parent
if str(PUBLISH_DIR) not in sys.path:
    sys.path.insert(0, str(PUBLISH_DIR))

import topic_prefs  # noqa: E402


def _load_module(name: str, filename: str):
    spec = importlib.util.spec_from_file_location(name, PUBLISH_DIR / filename)
    assert spec and spec.loader
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


daily_topics = _load_module("daily_ai_topics_mod", "daily-ai-topics.py")
tg_bot = _load_module("telegram_approval_bot_mod", "telegram-approval-bot.py")


class TestPinnedTopicsAndBlueprints(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory()
        self.tmp_path = Path(self.tmp.name)
        self.p_prefs = mock.patch.object(topic_prefs, "PREFS_FILE", self.tmp_path / "prefs.json")
        self.p_pinned = mock.patch.object(topic_prefs, "PINNED_TOPICS_FILE", self.tmp_path / "pinned.json")
        self.p_prefs.start()
        self.p_pinned.start()

    def tearDown(self) -> None:
        self.p_pinned.stop()
        self.p_prefs.stop()
        self.tmp.cleanup()

    def test_add_load_and_pick_lifecycle(self) -> None:
        entry = topic_prefs.add_pinned_topic(
            {
                "pinned_id": "test-ep04",
                "title": "用 AI 提升孩子學習效率！免費 3 招變家教",
                "angle": "自訂切角",
                "blueprint_path": "episodes/blueprints/ai-kids-study-plan-a.md",
            }
        )
        self.assertEqual(entry["status"], "active")
        loaded = topic_prefs.load_pinned_topics(active_only=True)
        self.assertEqual(len(loaded), 1)
        self.assertEqual(loaded[0]["pinned_id"], "test-ep04")

        # Picking marks it as picked so it does not keep repeating on later days
        topic_prefs.record_feedback(loaded[0], "pick")
        self.assertEqual(topic_prefs.load_pinned_topics(active_only=True), [])
        all_items = topic_prefs.load_pinned_topics(active_only=False)
        self.assertEqual(all_items[0]["status"], "picked")

    def test_reject_dismisses_pinned_topic(self) -> None:
        topic_prefs.add_pinned_topic({"pinned_id": "test-rej", "title": "測試置頂被退掉"})
        loaded = topic_prefs.load_pinned_topics(active_only=True)
        topic_prefs.record_feedback(loaded[0], "down")
        self.assertEqual(topic_prefs.load_pinned_topics(active_only=True), [])

    def test_pick_top5_places_pinned_first_and_keeps_total_five(self) -> None:
        topic_prefs.add_pinned_topic(
            {
                "pinned_id": "ep04-plan-a",
                "title": "用 AI 提升孩子學習效率！別再直接問答案",
                "angle": "華頓 -17% 開場＋免費 3 招家教",
                "blueprint_path": "episodes/blueprints/ai-kids-study-plan-a.md",
            }
        )
        fake_feed = [
            {"title": f"免費 AI 工具教學新聞第 {i} 則 - 測試媒體", "url": f"https://example.com/{i}", "source": "Google News 台灣 AI"}
            for i in range(1, 8)
        ]
        with mock.patch.object(daily_topics, "fetch_feed", return_value=fake_feed), \
             mock.patch.object(daily_topics, "bilibili_enabled", return_value=False):
            top5 = daily_topics.pick_top5()

        self.assertEqual(len(top5), 5)
        self.assertEqual(top5[0]["pinned_id"], "ep04-plan-a")
        self.assertEqual(top5[0]["angle"], "華頓 -17% 開場＋免費 3 招家教")
        self.assertEqual(top5[0]["blueprint_path"], "episodes/blueprints/ai-kids-study-plan-a.md")

        # Custom --query search should NOT be hijacked by pinned daily topic
        with mock.patch.object(daily_topics, "fetch_feed", return_value=fake_feed), \
             mock.patch.object(daily_topics, "bilibili_enabled", return_value=False):
            searched = daily_topics.pick_top5(query="AI 工具")
        self.assertTrue(all(not x.get("pinned_id") for x in searched))

    def test_blueprint_loader_valid_and_blocks_path_traversal(self) -> None:
        md = tg_bot.load_topic_blueprint_md("episodes/blueprints/ai-kids-study-plan-a.md")
        self.assertIn("已核定企劃藍圖", md)
        self.assertIn("華頓商學院", md)
        self.assertEqual(tg_bot.load_topic_blueprint_md("../.env.local"), "")
        self.assertEqual(tg_bot.load_topic_blueprint_md("/etc/passwd"), "")


if __name__ == "__main__":
    unittest.main()
