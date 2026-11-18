"""
大盤：TWSE 加權指數解析、HiStock 台股大盤頁解析、大盤 AI 資料包
"""

import asyncio
import os
import sys
from datetime import date

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from crawler.histock_market import parse_market_page  # noqa: E402
from data_adapters.taiex import is_index, parse_index_ohlc, parse_turnover  # noqa: E402
from tests.test_ai_panel import D, FakeProvider, _bars  # noqa: E402

HTML_ROWS = """
<html><body>
<div class="quote"><h3>加權指數</h3>
 <ul><li>成交 <span>46,992.48</span></li><li>漲跌 <span>▲699.55</span></li>
 <li>漲幅 <span>+1.51%</span></li><li>金額(億) <span>1,050</span></li></ul></div>
<table><tr><th>市場</th><th colspan="2">比例</th><th>漲停</th><th>上漲</th><th>平盤</th><th>下跌</th><th>跌停</th><th>紅K</th><th>黑K</th></tr>
<tr><td>上市</td><td>70.4%</td><td>5.1%</td><td>8</td><td>705</td><td>246</td><td>51</td><td>0</td><td>339</td><td>241</td></tr>
<tr><td>上櫃</td><td>65.4%</td><td>6%</td><td>8</td><td>437</td><td>191</td><td>40</td><td>0</td><td>164</td><td>161</td></tr></table>
<table><tr><th>區間</th><th>外資</th><th>投信</th><th>自營</th><th>總計</th></tr>
<tr><td>2026/10/20</td><td>-795.4</td><td>187.6</td><td>-355.8</td><td>-963.6</td></tr>
<tr><td>一週</td><td>-5,250.2</td><td>993</td><td>-2,125.5</td><td>-6,383.1</td></tr></table>
</body></html>
"""


def test_histock_parse():
    d = parse_market_page(HTML_ROWS)
    q = d["quote"]
    assert q["price"] == 46992.48 and q["change"] == 699.55 and q["change_pct"] == 1.51 and q["amount_100m"] == 1050
    b = d["breadth"]["twse"]
    assert b["up"] == 705 and b["down"] == 51 and b["limit_up"] == 8 and b["up_ratio_pct"] == 70.4
    assert d["breadth"]["tpex"]["black_k"] == 161
    assert d["inst_flow"][1] == {"period": "一週", "foreign": -5250.2, "trust": 993.0, "dealer": -2125.5, "total": -6383.1}


def test_histock_quote_down_day():
    html = "<div>加權指數 成交 45,100.10 漲跌 ▼320.5 漲幅 -0.71% 金額(億) 980</div>"
    q = parse_market_page(html)["quote"]
    assert q["change"] == -320.5 and q["change_pct"] == -0.71


def test_histock_missing_tables_is_safe():
    d = parse_market_page("<html><body>維護中</body></html>")
    assert d["quote"]["price"] is None and d["breadth"] == {} and d["inst_flow"] == []


def test_taiex_parsers():
    ohlc = {"stat": "OK", "fields": ["日期", "開盤指數", "最高指數", "最低指數", "收盤指數"],
            "data": [["115/10/01", "46,000.10", "46,500.00", "45,900.00", "46,292.93"]]}
    r = parse_index_ohlc(ohlc)[0]
    assert r["date"] == date(2026, 10, 1) and r["close"] == 46292.93
    fm = {"stat": "OK", "fields": ["日期", "成交股數", "成交金額", "成交筆數", "發行量加權股價指數", "漲跌點數"],
          "data": [["115/10/01", "8,000,000,000", "105,000,000,000", "4,000,000", "46,292.93", "120.5"]]}
    assert parse_turnover(fm)[date(2026, 10, 1)] == 1050.0
    assert is_index("taiex") and is_index("^TWII") and not is_index("2330")


def test_market_judgment_end_to_end(tmp_path, monkeypatch):
    from sqlalchemy import create_engine
    from sqlalchemy.orm import sessionmaker
    import ai_judge.market_context as mc
    from ai_judge.service import run_judgment
    from database.models import Base
    import database.models_ai  # noqa: F401
    import database.models_futures as mf
    from data_adapters.base import MarketDataAdapter
    from data_adapters.taiwan import TaiwanAdapter

    eng = create_engine(f"sqlite:///{tmp_path}/m.db")
    Base.metadata.create_all(eng)
    mf.Base.metadata.create_all(eng)
    db = sessionmaker(bind=eng)()
    db.add(mf.MarginTradingData(date=date(2026, 10, 20), market_type="weighted", margin_balance=3500.5, margin_change=-12.3))
    db.commit()

    snap = {"ok": True, **parse_market_page(HTML_ROWS), "fetched_at": "2026-10-21T09:06:00"}
    monkeypatch.setattr(mc, "fetch_market_snapshot", lambda force=False: snap)
    monkeypatch.setattr(mc, "ensure_fresh", lambda db: None)

    class Idx(MarketDataAdapter):
        calls = 0

        def get_daily(self, symbol, months=6):
            Idx.calls += 1
            return _bars()

    TaiwanAdapter._board_cache.clear()
    ad = TaiwanAdapter(twse=Idx(), tpex=Idx(), taiex=Idx())
    ps = [FakeProvider("claude", D("long", 0.8, "hold")), FakeProvider("openai", D("long", 0.7, "hold"))]
    r = asyncio.run(run_judgment(db, "大盤", ps, ad))
    assert r.symbol == "TAIEX" and r.context_summary["live_quote"]["price"] == 46992.48
    prompt = ps[0].prompts[0]
    assert '"instrument": "index"' in prompt and "margin_balance" in prompt and "up_ratio_pct" in prompt


FIX = os.path.join(os.path.dirname(__file__), "fixtures")


def _fx(name):
    with open(os.path.join(FIX, f"histock_{name}_last.html"), encoding="utf-8") as f:
        return f.read()


def test_real_histock_pages_2026_10_21():
    """用 2026-10-21 實際抓到的 HiStock 頁面驗證（改版時這個測試會先壞）"""
    from crawler.histock_chips import parse_margin, parse_option, parse_three
    m = parse_market_page(_fx("market"))
    assert m["quote"] == {"name": "加權指數", "price": 46887.77, "change": 594.84, "change_pct": 1.28, "amount_100m": 8332.0}
    assert m["breadth"]["twse"]["up"] == 604 and len(m["inst_flow"]) >= 10
    today = date(2026, 10, 21)
    t = parse_three(_fx("three"), today)[date(2026, 10, 21)]
    assert t["inst_foreign"] == 9.6 and t["fut_oi_foreign"] == -86072 and t["top10_special"] == 10876
    o = parse_option(_fx("option"), today)[date(2026, 10, 21)]
    assert o["opt_pc_oi"] == 62.9 and o["index_close"] == 46888
    mg = parse_margin(_fx("margin"), today)
    assert len(mg) == 30 and mg[date(2026, 10, 20)]["margin_balance"] == 6381.0
