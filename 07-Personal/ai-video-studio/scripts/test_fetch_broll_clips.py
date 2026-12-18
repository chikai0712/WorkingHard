#!/usr/bin/env python3
"""Unit tests for fetch-broll-clips.py and qa-gates.py cutaway validation."""
from __future__ import annotations

import importlib.util
import json
import tempfile
import unittest
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent


def _load_module(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    assert spec and spec.loader
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


broll = _load_module("fetch_broll_clips", PROJECT_ROOT / "scripts" / "fetch-broll-clips.py")
qa = _load_module("qa_gates", PROJECT_ROOT / "scripts" / "qa-gates.py")


class TestBrollAndCutaways(unittest.TestCase):
    def test_pick_best_pexels_prefers_1080p_landscape(self) -> None:
        sample = [
            {
                "id": 101,
                "duration": 9,
                "video_files": [
                    {"file_type": "video/mp4", "width": 1080, "height": 1920, "fps": 30, "link": "https://ex/vert.mp4"},
                    {"file_type": "video/mp4", "width": 1920, "height": 1080, "fps": 30, "link": "https://ex/hd.mp4"},
                    {"file_type": "video/mp4", "width": 3840, "height": 2160, "fps": 30, "link": "https://ex/4k.mp4"},
                ],
            }
        ]
        picked = broll.pick_best_pexels_video(sample, min_duration=5.0, orientation="landscape")
        self.assertIsNotNone(picked)
        vid_id, url, meta = picked
        self.assertEqual(vid_id, 101)
        self.assertEqual(url, "https://ex/hd.mp4")
        self.assertEqual(meta["width"], 1920)

    def test_pick_best_pexels_respects_exclude_ids_and_min_duration(self) -> None:
        sample = [
            {
                "id": 201,
                "duration": 3,
                "video_files": [{"file_type": "video/mp4", "width": 1920, "height": 1080, "link": "https://ex/short.mp4"}],
            },
            {
                "id": 202,
                "duration": 10,
                "video_files": [{"file_type": "video/mp4", "width": 1920, "height": 1080, "link": "https://ex/dup.mp4"}],
            },
        ]
        self.assertIsNone(broll.pick_best_pexels_video(sample, min_duration=5.0, exclude_ids={202}))

    def test_ensure_safe_public_out_blocks_traversal(self) -> None:
        ok = broll.ensure_safe_public_out(Path("public/episodes/ep10/broll/test.mp4"))
        self.assertTrue(str(ok).endswith("public/episodes/ep10/broll/test.mp4"))
        with self.assertRaises(ValueError):
            broll.ensure_safe_public_out(Path("episodes/../../etc/passwd"))

    def test_manifest_rejects_path_traversal_filename(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            m = Path(td) / "manifest.json"
            m.write_text(json.dumps({
                "episode_dir": "episodes/ep10/broll",
                "clips": [{"filename": "../evil.mp4", "query": "office"}],
            }), encoding="utf-8")
            with self.assertRaises(ValueError):
                broll.load_manifest_jobs(m)

    def test_qa_gate_schema_validates_cutaways(self) -> None:
        ep_bad = {
            "chapters": [{"id": "c1", "label": "01", "startSec": 0, "endSec": 20}],
            "scenes": [
                {
                    "id": "S01",
                    "type": "key-metrics",
                    "chapterId": "c1",
                    "durationSec": 20.0,
                    "data": {},
                    "cutaways": [
                        {"startSec": 5.0, "endSec": 25.0, "videoPath": "episodes/nonexistent/clip.mp4"},
                    ],
                    "captions": [],
                }
            ],
        }
        res = qa.gate_schema(ep_bad, PROJECT_ROOT)
        self.assertFalse(res["passed"])
        self.assertTrue(any("endSec" in e for e in res["errors"]))
        self.assertTrue(any("缺少紀實素材" in e for e in res["errors"]))


if __name__ == "__main__":
    unittest.main()
