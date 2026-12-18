#!/usr/bin/env python3
"""Unit tests for Framework v2.0 ('先震撼、後冷靜'): Gate-0 preflight & publish pack parser."""
from __future__ import annotations

import importlib.util
import json
import sys
import tempfile
import unittest
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(PROJECT_ROOT / "scripts" / "publish"))

import common  # noqa: E402

# Load scripts/qa-gates.py dynamically (filename has hyphen)
spec = importlib.util.spec_from_file_location("qa_gates", PROJECT_ROOT / "scripts" / "qa-gates.py")
qa_gates = importlib.util.module_from_spec(spec)
assert spec and spec.loader
spec.loader.exec_module(qa_gates)


class TestFrameworkV2(unittest.TestCase):
    def _sample_episode(self) -> dict:
        return {
            "id": "ep99-demo",
            "channelName": "AI 條條通",
            "title": "Test Title",
            "framework": "shock-then-calm",
            "preflight": {
                "product": "TestAI",
                "oldPain": "以前手動排程要花 2 小時",
                "maxNumber": "快 26 倍",
                "demos": {
                    "extreme": "30 秒剪完多機位影片",
                    "daily": "一句話排完行程與信件",
                    "pro": "24 小時自動除錯交件",
                },
                "realCase": "獨立設計師靠它一晚做完過去兩週的互動原型",
                "threeLimits": {
                    "privacy": "個人版預設開啟訓練須手動關閉",
                    "barrier": "目前僅付費 Plus/Pro 帳號可用",
                    "cost": "月費 20 美元，開最強檔額度消耗快 3 倍",
                },
            },
            "scenes": [
                {
                    "id": "S01",
                    "type": "broll-hook",
                    "captions": [
                        {
                            "startSec": 0.0,
                            "endSec": 3.0,
                            "text": "不用碰鍵盤滑鼠，光用講話就能操作整台電腦，而且快 26 倍！",
                            "en": "No keyboard or mouse—just talk to control your computer, 26x faster!",
                        }
                    ],
                },
                {
                    "id": "S07",
                    "type": "cold-water",
                    "captions": [
                        {
                            "startSec": 0.0,
                            "endSec": 5.0,
                            "text": "潑三盆冷水：隱私先關訓練、目前限 Plus 月費 20 美元方案。",
                            "en": "Three cold-water checks: opt out of training, Plus plan costs $20/month.",
                        }
                    ],
                },
                {
                    "id": "S08",
                    "type": "channel-outro",
                    "captions": [
                        {
                            "startSec": 0.0,
                            "endSec": 4.0,
                            "text": "如果是你，最想把哪件雜事交給它？留言告訴我！",
                            "en": "Which chore would you hand off first? Comment below!",
                        }
                    ],
                },
            ],
        }

    def test_preflight_passes_complete_episode(self) -> None:
        res = qa_gates.gate_preflight(self._sample_episode())
        self.assertTrue(res["passed"], f"Unexpected errors: {res['errors']}")
        self.assertEqual(res["errors"], [])

    def test_preflight_blocks_missing_max_number_or_real_case(self) -> None:
        ep = self._sample_episode()
        ep["preflight"]["maxNumber"] = ""
        ep["preflight"]["realCase"] = ""
        res = qa_gates.gate_preflight(ep)
        self.assertFalse(res["passed"])
        joined = "\n".join(res["errors"])
        self.assertIn("maxNumber", joined)
        self.assertIn("realCase", joined)

    def test_preflight_blocks_greeting_and_missing_cost(self) -> None:
        ep = self._sample_episode()
        ep["scenes"][0]["captions"][0]["text"] = "大家好歡迎回到頻道，今天介紹新工具"
        ep["scenes"][1]["captions"][0]["text"] = "這工具超強完全沒缺點"
        ep["scenes"][1]["type"] = "key-metrics"
        res = qa_gates.gate_preflight(ep)
        self.assertFalse(res["passed"])
        joined = "\n".join(res["errors"])
        self.assertIn("檢查項 #1", joined)
        self.assertIn("檢查項 #5", joined)
        self.assertIn("檢查項 #6", joined)

    def test_publish_pack_modern_headers_and_ep08(self) -> None:
        ep08_json = PROJECT_ROOT / "episodes" / "ep08-gpt63-astra" / "episode.json"
        payload = common.build_publish_payload(ep08_json)
        self.assertIn("GPT-6.3 Astra 教學", payload["title"])
        self.assertNotIn("太誇張", payload["title"])
        self.assertGreaterEqual(len(payload["tags"]), 12)
        self.assertIn("00:00 開場預告", payload["description"])

    def test_publish_pack_social_override_keeps_fb_link_free(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            ep_dir = Path(tmp) / "ep99"
            ep_dir.mkdir()
            ep_json = ep_dir / "episode.json"
            ep_json.write_text(json.dumps({"id": "ep99", "title": "Fallback"}), encoding="utf-8")
            pack = ep_dir / "YOUTUBE_PUBLISH_PACK.md"
            pack.write_text(
                "# Pack\n\n"
                "## 🎯 主標題\n`測試主標題`\n\n"
                "## 📝 影片簡介\n測試簡介內容\n\n"
                "## 📣 貼文文案（先震撼、後冷靜）\n"
                "OpenAI 端出新品，工作流真的變了。\n"
                "完整整理在這裡：[連結]\n"
                "看 https://example.com/test\n"
                "#OpenAI #AI條條通\n\n"
                "## 🏷️ 15 組標籤\n`tag1, tag2, tag3`\n",
                encoding="utf-8",
            )
            payload = common.build_publish_payload(ep_json)
            self.assertEqual(payload["title"], "測試主標題")
            self.assertEqual(payload["tags"], ["tag1", "tag2", "tag3"])
            self.assertTrue(payload["threads_intro"].startswith("OpenAI 端出新品"))
            self.assertNotIn("https://", payload["facebook_caption"])
            self.assertIn("第一則留言", payload["facebook_caption"])


if __name__ == "__main__":
    unittest.main(verbosity=2)
