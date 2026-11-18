"""
上櫃 adapter、上市/上櫃自動判別、觀察名單批次判斷
執行：cd backend && python -m pytest tests -q
"""

import asyncio
import os
import sys
from datetime import date

import pytest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from data_adapters.base import MarketDataAdapter  # noqa: E402
from data_adapters.taiwan import TaiwanAdapter  # noqa: E402
from data_adapters.tpex import parse_tpex_daily, parse_tpex_insti  # noqa: E402
from tests.test_ai_panel import D, FakeProvider, _bars  # noqa: E402


def test_tpex_daily_new_format():
    data = {"stat": "ok", "tables": [{"fields": ["日 期", "成交張數", "成交仟元", "開盤", "最高", "最低", "收盤", "漲跌", "筆數"],
                                       "data": [["115/10/01", "1,234", "5,000", "400.5", "410", "398", "405", "+4.5", "900"]]}]}
    r = parse_tpex_daily(data)[0]
    assert r["date"] == date(2026, 10, 1) and r["close"] == 405 and r["volume"] == 1234000


def test_tpex_daily_old_format():
    data = {"aaData": [["115/09/30＊", "2,000", "1", "10", "11", "9", "10.5", "0.5", "3"]]}
    r = parse_tpex_daily(data)[0]
    assert r["date"] == date(2026, 9, 30) and r["volume"] == 2000000 and r["high"] == 11


def test_tpex_insti_positional_fallback():
    row = ["6488", "環球晶"] + ["0"] * 22
    row[4], row[13], row[22], row[23] = "1,000", "-200", "50", "850"
    v = parse_tpex_insti({"aaData": [row]})["6488"]
    assert v == {"foreign": 1000.0, "trust": -200.0, "dealer": 50.0, "total": 850.0}


class _Src(MarketDataAdapter):
    def __init__(self, name, has, insti=None):
        self.name, self.has, self.insti, self.calls = name, has, insti or {}, 0

    def get_daily(self, symbol, months=6):
        self.calls += 1
        return _bars() if symbol in self.has else None

    def get_institutional(self, d):
        self.calls += 1
        return self.insti


def test_taiwan_adapter_routes_and_caches():
    TaiwanAdapter._board_cache.clear(); TaiwanAdapter._insti_cache.clear()
    twse = _Src("twse", {"2330"}, {"2330": {"foreign": 1}})
    tpex = _Src("tpex", {"6488"}, {"6488": {"foreign": 2}})
    a = TaiwanAdapter(twse, tpex)
    assert a.get_daily("6488") is not None and a.board("6488") == "tpex"
    twse_calls = twse.calls
    a.get_daily("6488")                      # 已知是上櫃，不應再問 TWSE
    assert twse.calls == twse_calls
    assert a.get_daily("9999") is None
    m = a.get_institutional(date(2026, 10, 19))
    assert set(m) == {"2330", "6488"}
    before = twse.calls + tpex.calls
    a.get_institutional(date(2026, 10, 19))  # 同一天走快取
    assert twse.calls + tpex.calls == before


@pytest.fixture
def db(tmp_path):
    from sqlalchemy import create_engine
    from sqlalchemy.orm import sessionmaker
    from database.models import Base
    import database.models_ai  # noqa: F401
    eng = create_engine(f"sqlite:///{tmp_path}/w.db")
    Base.metadata.create_all(eng)
    s = sessionmaker(bind=eng)()
    yield s
    s.close()


def test_save_bars_overwrites_intraday_bar(db):
    from ai_judge.context import load_bars, save_bars
    df = _bars()
    save_bars(db, "2330", df)
    df2 = df.copy()
    df2.iloc[-1, df2.columns.get_loc("close")] += 5
    assert save_bars(db, "2330", df2) == 1
    assert load_bars(db, "2330")["close"].iloc[-1] == pytest.approx(df2["close"].iloc[-1])


def test_run_watchlist_digest_and_highlights(db, monkeypatch):
    import ai_judge.watchlist_runner as wr
    from database.models_ai import AIJudgment, WatchlistItem

    monkeypatch.setenv("AI_SCHEDULE_MARKET", "false")
    sent = []
    monkeypatch.setattr(wr, "send_telegram", lambda text: sent.append(text) or True)
    TaiwanAdapter._board_cache.clear(); TaiwanAdapter._insti_cache.clear()
    adapter = TaiwanAdapter(_Src("twse", {"2330"}), _Src("tpex", {"6488"}))

    last_close = float(_bars()["close"].iloc[-1])
    db.add_all([
        WatchlistItem(symbol="2330", kind="holding", cost=90, stop_loss=last_close + 1),  # 觸及停損
        WatchlistItem(symbol="6488", kind="focus"),
        WatchlistItem(symbol="1101", kind="watch"),                                       # 不在預設類型內
        WatchlistItem(symbol="9999", kind="focus"),                                       # 查無資料 → 失敗
    ])
    db.add(AIJudgment(symbol="6488", direction="short", action="sell", confidence=0.7, agreement=1,
                      status="consensus", result={}))
    db.commit()

    providers = [FakeProvider("claude", D("long", 0.8, "hold")), FakeProvider("openai", D("long", 0.8, "hold"))]
    s = asyncio.run(wr.run_watchlist(db, providers, adapter, notify=True))

    assert s["count"] == 2 and {r["symbol"] for r in s["results"]} == {"2330", "6488"}
    assert [f["symbol"] for f in s["failed"]] == ["9999"]
    hl = {r["symbol"]: r["highlight"] for r in s["results"]}
    assert any("停損" in w for w in hl["2330"])
    assert any("方向改變" in w for w in hl["6488"])
    assert "觀察名單 AI 判斷" in sent[0] and len(sent) == 3   # 總覽 + 2 則重點
    assert wr.LAST_RUN["status"] == "done"
    assert db.query(AIJudgment).filter(AIJudgment.trigger == "schedule").count() == 2


def test_run_watchlist_without_providers(db):
    import ai_judge.watchlist_runner as wr
    s = asyncio.run(wr.run_watchlist(db, [], None, notify=False))
    assert s["status"] == "skipped"


def test_run_watchlist_includes_market_first(db, monkeypatch):
    import ai_judge.market_context as mc
    import ai_judge.watchlist_runner as wr
    from database.models_ai import WatchlistItem

    monkeypatch.setenv("AI_SCHEDULE_MARKET", "true")
    monkeypatch.setattr(wr, "send_telegram", lambda text: True)
    monkeypatch.setattr(mc, "fetch_market_snapshot", lambda force=False: {"ok": False})
    TaiwanAdapter._board_cache.clear()
    adapter = TaiwanAdapter(_Src("twse", {"2330"}), _Src("tpex", set()), _Src("taiex", {"TAIEX"}))
    db.add(WatchlistItem(symbol="2330", kind="holding"))
    db.commit()
    ps = [FakeProvider("claude", D("long", 0.8, "hold")), FakeProvider("openai", D("long", 0.8, "hold"))]
    s = asyncio.run(wr.run_watchlist(db, ps, adapter, notify=False))
    assert [r["symbol"] for r in s["results"]] == ["TAIEX", "2330"]
