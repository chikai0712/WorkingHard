"""
HiStock 籌碼子頁解析、存檔、一個月摘要
"""

import asyncio
import os
import sys
from datetime import date

import pytest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from crawler.histock_chips import _to_date, parse_margin, parse_option, parse_three  # noqa: E402

TODAY = date(2026, 10, 21)

THREE = """
<table><tr><th>日期</th><th>外資</th><th>投信</th><th>自營(總)</th><th>自營自買</th><th>自營避險</th><th>總計</th></tr>
<tr><td>10/20</td><td>-795.40</td><td>187.59</td><td>-355.79</td><td>-100.00</td><td>-255.79</td><td>-963.60</td></tr>
<tr><td>10/19</td><td>-1,000.00</td><td>100.00</td><td>0</td><td>0</td><td>0</td><td>-900.00</td></tr></table>
<table><tr><th>日期</th><th>外資</th><th>投信</th><th>自營</th><th>總計</th></tr>
<tr><td>10/21</td><td>0</td><td>0</td><td>0</td><td>0</td></tr>
<tr><td>10/20</td><td>-89,748</td><td>84,389</td><td>2,700</td><td>-2,659</td></tr>
<tr><td>10/19</td><td>-91,145</td><td>84,100</td><td>2,829</td><td>-4,216</td></tr></table>
<table><tr><th>日期</th><th>前五大</th><th>前十大</th><th>前五特</th><th>前十特</th></tr>
<tr><td>10/20</td><td>-2,483</td><td>-4,132</td><td>374</td><td>-1,755</td></tr></table>
"""

OPTION = """
<table><tr><th rowspan="2">日期</th><th colspan="3">台股大盤</th><th colspan="3">交易口數淨額</th><th>P/C比</th><th colspan="6">未平倉口數</th><th>P/C比</th></tr>
<tr><th>指數</th><th>漲跌</th><th>漲跌幅</th><th>外資</th><th>投信</th><th>自營</th><th></th><th>外資</th><th>昨日差異</th><th>投信</th><th>昨日差異</th><th>自營</th><th>昨日差異</th><th></th></tr>
<tr><td>10/20</td><td>46293</td><td>-529.15</td><td>-1.13%</td><td>-1,700</td><td>-1,697</td><td>7,029</td><td>85.1%</td>
<td>-7,701</td><td>-1,200</td><td>3,000</td><td>-500</td><td>10,000</td><td>800</td><td>66.2%</td></tr></table>
"""

MARGIN = """
<table><tr><th>日期</th><th>融資餘額(億)</th><th>融資增加(億)</th><th>融券餘額(張)</th><th>融券增加(張)</th><th>價格</th><th>比例</th><th>成交量(億)</th></tr>
<tr><td>10/20</td><td>6,381.0</td><td>-25.2</td><td>215,912</td><td>14,001</td><td>46,292.93</td><td>-1.13%</td><td>7,586.8</td></tr>
<tr><td>10/19</td><td>6,406.2</td><td>-49.8</td><td>201,916</td><td>-31,686</td><td>46,822.08</td><td>-0.61%</td><td>8,251.0</td></tr></table>
"""


def test_to_date_handles_year_boundary():
    assert _to_date("10/20", TODAY) == date(2026, 10, 20)
    assert _to_date("12/30", date(2027, 1, 5)) == date(2026, 12, 30)
    assert _to_date("2026/09/04") == date(2026, 9, 4)
    assert _to_date("合計") is None


def test_parse_three():
    d = parse_three(THREE, TODAY)
    r = d[date(2026, 10, 20)]
    assert r["inst_foreign"] == -795.40 and r["inst_dealer_hedge"] == -255.79 and r["inst_total"] == -963.60
    assert r["fut_oi_foreign"] == -89748 and r["fut_oi_total"] == -2659
    assert r["top10"] == -4132 and r["top10_special"] == -1755
    assert date(2026, 10, 21) not in d   # 全 0 佔位列略過


def test_parse_option_two_header_rows():
    r = parse_option(OPTION, TODAY)[date(2026, 10, 20)]
    assert r["index_close"] == 46293 and r["index_change_pct"] == -1.13
    assert r["opt_vol_dealer"] == 7029 and r["opt_pc_volume"] == 85.1
    assert r["opt_oi_foreign"] == -7701 and r["opt_oi_dealer_chg"] == 800 and r["opt_pc_oi"] == 66.2


def test_parse_margin():
    r = parse_margin(MARGIN, TODAY)[date(2026, 10, 19)]
    assert r == {"margin_balance": 6406.2, "margin_change": -49.8, "short_balance": 201916, "short_change": -31686,
                 "index_close": 46822.08, "index_change_pct": -0.61, "turnover_100m": 8251.0}


@pytest.fixture
def db(tmp_path):
    from sqlalchemy import create_engine
    from sqlalchemy.orm import sessionmaker
    from database.models import Base
    import database.models_ai  # noqa: F401
    eng = create_engine(f"sqlite:///{tmp_path}/c.db")
    Base.metadata.create_all(eng)
    s = sessionmaker(bind=eng)()
    yield s
    s.close()


def _merged():
    m = {}
    for part in (parse_three(THREE, TODAY), parse_option(OPTION, TODAY), parse_margin(MARGIN, TODAY)):
        for d, v in part.items():
            m.setdefault(d, {}).update(v)
    return m


def test_upsert_and_summary(db):
    from ai_judge.chips_store import load_chips, summarize_chips, upsert_chips
    assert upsert_chips(db, _merged()) == 2
    assert upsert_chips(db, _merged()) == 0                       # 重抓同樣資料不重複寫
    assert upsert_chips(db, {date(2026, 10, 20): {"margin_balance": 6390.0}}) == 1   # 數值修正會更新
    rows = load_chips(db)
    assert [r["date"] for r in rows] == ["2026-10-19", "2026-10-20"]
    s = summarize_chips(rows)
    assert s["foreign_spot_sum_5d_100m"] == -1795.4
    assert s["foreign_spot_streak"] == "連賣 2 天"
    assert s["foreign_futures_oi_change_5d"] == 1397
    assert s["margin_balance_latest_100m"] == 6390.0


def test_market_context_uses_chips_month(db, monkeypatch):
    import ai_judge.market_context as mc
    from ai_judge.chips_store import upsert_chips
    from tests.test_ai_panel import _bars
    upsert_chips(db, _merged())
    monkeypatch.setattr(mc, "ensure_fresh", lambda db: None)
    ctx = mc.build_market_context(db, _bars(), snapshot={"ok": False})
    cm = ctx["chips_month"]
    assert cm["summary"]["days"] == 2 and cm["daily"][-1]["opt_pc_oi"] == 66.2
    assert "top5" not in cm["daily"][-1]          # 明細只帶精簡欄位
    assert ctx["derivatives_and_credit"] is None


def test_chips_api(db, monkeypatch):
    from fastapi import FastAPI
    from fastapi.testclient import TestClient
    import api.market as m
    from ai_judge.chips_store import upsert_chips
    from database.session import get_db
    upsert_chips(db, _merged())
    app = FastAPI()
    app.include_router(m.router, prefix="/api/market")
    app.dependency_overrides[get_db] = lambda: db
    body = TestClient(app).get("/api/market/chips?days=30").json()
    assert len(body["daily"]) == 2 and body["summary"]["option_pc_oi_latest"] == 66.2
