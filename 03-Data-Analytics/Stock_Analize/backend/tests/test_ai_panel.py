"""
AI 評審團測試（不打真實 API，用假模型）
執行：cd backend && python -m pytest tests/test_ai_panel.py -q
"""

import asyncio
import json
import os
import sys
from datetime import date, timedelta

import numpy as np
import pandas as pd
import pytest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
os.environ.setdefault("DATABASE_URL", "sqlite:///./_test_ai.db")

from ai_judge.panel import JudgePanel  # noqa: E402
from ai_judge.providers import LLMProvider, extract_json  # noqa: E402
from screener.rules import evaluate  # noqa: E402


class FakeProvider(LLMProvider):
    """第一輪回 r1，第二輪回 r2（None 則沿用 r1）；fail=True 時丟例外"""

    def __init__(self, name, r1, r2=None, fail=False, fail_round2=False):
        self.name, self.model, self.mode = name, f"{name}-fake", "fake"
        self.r1, self.r2, self.fail, self.fail_round2 = r1, r2, fail, fail_round2
        self.prompts = []

    async def complete(self, system, user):
        self.prompts.append(user)
        if self.fail:
            raise RuntimeError("boom")
        is_r2 = "第二輪" in user
        if is_r2 and self.fail_round2:
            raise RuntimeError("r2 boom")
        payload = (self.r2 or self.r1) if is_r2 else self.r1
        return "```json\n" + json.dumps(payload, ensure_ascii=False) + "\n```"


def D(direction, conf, action, **kw):
    return {"direction": direction, "confidence": conf, "action": action,
            "reasons": kw.get("reasons", [f"{direction} 理由"]), "risk": ["風險"],
            "invalid_if": [f"{direction} 失效"], **{k: v for k, v in kw.items() if k != "reasons"}}


CTX = {"symbol": "2330", "as_of": "2026-10-19", "price": 1000}


def run(panel):
    return asyncio.run(panel.judge("2330", CTX))


def test_extract_json_tolerates_noise():
    assert extract_json('好的，以下是結果：\n```json\n{"a": "x}y", "b": {"c": 1}}\n```\n謝謝')["b"]["c"] == 1


def test_consensus_all_agree():
    ps = [FakeProvider(n, D("long", 0.8, "buy")) for n in ("claude", "openai", "gemini")]
    r = run(JudgePanel(ps))
    assert r.status == "consensus" and r.direction.value == "long"
    assert r.action.value == "buy" and not r.gated
    assert len(r.round1) == 3 and all(d.round == 2 for d in r.final)


def test_split_is_gated_to_watch():
    ps = [FakeProvider("claude", D("long", 0.8, "buy")),
          FakeProvider("openai", D("short", 0.8, "sell")),
          FakeProvider("gemini", D("neutral", 0.7, "hold"))]
    r = run(JudgePanel(ps))
    assert r.status == "split" and r.gated and r.action.value in ("watch", "hold")


def test_cross_review_can_change_mind():
    ps = [FakeProvider("claude", D("long", 0.8, "buy")),
          FakeProvider("openai", D("long", 0.7, "buy")),
          FakeProvider("gemini", D("short", 0.6, "sell"),
                       r2=D("long", 0.65, "buy", critique="被說服", changed=True))]
    r = run(JudgePanel(ps))
    assert r.status == "consensus"
    g = next(d for d in r.final if d.provider == "gemini")
    assert g.changed and g.critique == "被說服"
    # 第二輪提示應包含匿名的其他分析師意見，而非品牌名稱
    r2_prompt = ps[2].prompts[-1]
    assert "分析師A" in r2_prompt and "claude" not in r2_prompt


def test_low_confidence_gated():
    ps = [FakeProvider("claude", D("long", 0.55, "buy")), FakeProvider("openai", D("long", 0.5, "buy"))]
    r = run(JudgePanel(ps, min_confidence=0.6))
    assert r.gated and r.action.value == "watch"


def test_provider_failure_is_recorded_and_single_is_gated():
    ps = [FakeProvider("claude", D("long", 0.9, "buy")), FakeProvider("openai", {}, fail=True)]
    r = run(JudgePanel(ps))
    assert r.status == "single" and r.gated
    assert any(e.provider == "openai" for e in r.errors)


def test_round2_failure_falls_back_to_round1():
    ps = [FakeProvider("claude", D("long", 0.8, "buy")),
          FakeProvider("openai", D("long", 0.8, "buy"), fail_round2=True)]
    r = run(JudgePanel(ps))
    o = next(d for d in r.final if d.provider == "openai")
    assert o.round == 1 and r.status == "consensus"


def test_percent_confidence_and_bad_action_normalized():
    ps = [FakeProvider("claude", D("short", 85, "buy")), FakeProvider("openai", D("short", 0.8, "sell"))]
    r = run(JudgePanel(ps))
    c = next(d for d in r.final if d.provider == "claude")
    assert c.confidence == 0.85 and c.action.value == "watch"


def _bars(n=80, trend=1.0):
    rng = np.random.default_rng(0)
    close = 100 + np.cumsum(rng.normal(trend * 0.3, 1, n))
    idx = [date(2026, 6, 1) + timedelta(days=i) for i in range(n)]
    return pd.DataFrame({"open": close - 0.5, "high": close + 1, "low": close - 1.5,
                         "close": close, "volume": rng.integers(1000, 5000, n).astype(float)}, index=idx)


def test_screener_evaluate():
    s = evaluate(_bars())
    assert 0 <= s["health_score"] <= 100
    assert s["rule_suggestion"] in ("strong_buy", "lean_long", "strong_sell", "lean_short", "neutral")
    with pytest.raises(ValueError):
        evaluate(_bars(10))


def test_api_end_to_end(tmp_path, monkeypatch):
    from fastapi import FastAPI
    from fastapi.testclient import TestClient
    from sqlalchemy import create_engine
    from sqlalchemy.orm import sessionmaker

    import api.ai as ai_api
    import api.screener as scr_api
    import api.watchlist as wl_api
    from ai_judge.context import save_bars
    from database.models import Base
    import database.models_ai  # noqa: F401
    from database.session import get_db

    eng = create_engine(f"sqlite:///{tmp_path}/t.db", connect_args={"check_same_thread": False})
    Base.metadata.create_all(eng)
    S = sessionmaker(bind=eng)
    with S() as db:
        save_bars(db, "2330", _bars())

    def _db():
        db = S()
        try:
            yield db
        finally:
            db.close()

    app = FastAPI()
    app.include_router(ai_api.router, prefix="/api/ai")
    app.include_router(wl_api.router, prefix="/api/watchlist")
    app.include_router(scr_api.router, prefix="/api/screener")
    app.dependency_overrides[get_db] = _db
    app.dependency_overrides[ai_api.get_adapter] = lambda: None
    app.dependency_overrides[ai_api.get_providers] = lambda: [
        FakeProvider("claude", D("long", 0.8, "buy")), FakeProvider("openai", D("long", 0.75, "hold")),
        FakeProvider("gemini", D("neutral", 0.6, "watch"))]
    c = TestClient(app)

    assert c.put("/api/watchlist", json={"symbol": "2330", "kind": "holding", "cost": 90}).status_code == 200
    assert c.get("/api/watchlist").json()[0]["kind"] == "holding"

    r = c.post("/api/ai/judge/2330?fetch=false")
    assert r.status_code == 200, r.text
    body = r.json()
    assert body["status"] == "majority" and body["direction"] == "long"
    assert body["context_summary"]["screener"]["health_score"] >= 0

    hist = c.get("/api/ai/judgments?symbol=2330").json()
    assert len(hist) == 1
    assert c.get(f"/api/ai/judgments/{hist[0]['id']}").json()["symbol"] == "2330"

    assert c.get("/api/screener").json()["count"] == 1
    assert c.post("/api/ai/judge/9999?fetch=false").status_code == 404


def test_parse_t86_fields():
    from data_adapters.twse import parse_t86
    data = {"fields": ["證券代號", "證券名稱", "外陸資買進股數(不含外資自營商)", "外陸資賣出股數(不含外資自營商)",
                       "外陸資買賣超股數(不含外資自營商)", "外資自營商買進股數", "外資自營商賣出股數", "外資自營商買賣超股數",
                       "投信買進股數", "投信賣出股數", "投信買賣超股數", "自營商買賣超股數",
                       "自營商買進股數(自行買賣)", "三大法人買賣超股數"],
            "data": [["2330", "台積電", "1", "2", "-1,234,000", "0", "0", "5", "10", "4", "6,000", "-300",
                      "0", "-1,228,300"]]}
    v = parse_t86(data)["2330"]
    assert v == {"foreign": -1234000.0, "trust": 6000.0, "dealer": -300.0, "total": -1228300.0}


def test_extract_json_prefers_last_decision_object():
    noisy = 'prompt echo {"symbol": "2330", "x": {"y": 1}}\nthinking...\n{"direction": "long", "confidence": 0.7}\n'
    assert extract_json(noisy)["direction"] == "long"
