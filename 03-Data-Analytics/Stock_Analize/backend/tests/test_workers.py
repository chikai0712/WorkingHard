"""
獨立 worker 框架、新聞、技術分析、系統狀態
"""

import os
import sys
from datetime import datetime

import pytest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from tests.test_ai_panel import _bars  # noqa: E402


@pytest.fixture
def Session(tmp_path, monkeypatch):
    from sqlalchemy import create_engine
    from sqlalchemy.orm import sessionmaker
    import database.session as ds
    from database.models import Base
    import database.models_ai  # noqa: F401
    eng = create_engine(f"sqlite:///{tmp_path}/w.db", connect_args={"check_same_thread": False})
    Base.metadata.create_all(eng)
    S = sessionmaker(bind=eng)
    monkeypatch.setattr(ds, "SessionLocal", S)
    return S


def test_worker_isolates_failures(Session):
    from database.models_ai import WorkerStatus
    from workers.base import Job, Worker

    def good(db):
        return {"n": 3}

    def bad(db):
        raise RuntimeError("TWSE 掛了")

    w = Worker("crawler", [Job("good", good), Job("bad", bad)])
    assert w.run_job(w.jobs[1]) is False
    assert w.run_job(w.jobs[0]) is True       # 前一個失敗不影響
    assert w.run_job(w.jobs[1]) is False
    db = Session()
    rows = {r.job: r for r in db.query(WorkerStatus)}
    assert rows["good"].status == "ok" and rows["good"].last_result == {"n": 3}
    assert rows["bad"].status == "error" and rows["bad"].fail_count == 2 and "TWSE" in rows["bad"].last_error


def test_system_api(Session):
    from fastapi import FastAPI
    from fastapi.testclient import TestClient
    import api.system as sysapi
    from database.session import get_db
    from workers.base import Job, Worker

    w = Worker("news", [Job("cnyes_tw", lambda db: 1), Job("ctee", lambda db: 1 / 0)])
    for j in w.jobs:
        w.run_job(j)
    w.heartbeat()

    def _db():
        d = Session()
        try:
            yield d
        finally:
            d.close()

    app = FastAPI()
    app.include_router(sysapi.router, prefix="/api/system")
    app.dependency_overrides[get_db] = _db
    body = {x["worker"]: x for x in TestClient(app).get("/api/system/workers").json()}
    assert body["news"]["alive"] and body["news"]["health"] == "degraded"
    assert body["crawler"]["health"] == "never"
    assert {j["job"] for j in body["news"]["jobs"]} == {"cnyes_tw", "ctee"}


RSS = """<?xml version="1.0" encoding="UTF-8"?><rss version="2.0"><channel><title>經濟日報</title>
<item><title>台積電(2330)法說優於預期 &amp; 鴻海跟漲</title><link>https://money.udn.com/money/story/5607/1</link>
<pubDate>Tue, 20 Oct 2026 12:58:44 +0800</pubDate><description><![CDATA[<p>聯發科也受惠</p>]]></description></item>
<item><title>大盤收漲</title><link>https://money.udn.com/money/story/5607/2</link><pubDate>Tue, 20 Oct 2026 04:00:00 GMT</pubDate></item>
</channel></rss>"""

CNYES = {"items": {"data": [{"newsId": 6635175, "title": "〈力積電法說〉Q4營收估後季增", "publishAt": 1792581190,
                             "summary": "", "market": [{"code": "6770", "name": "力積電"}]}]}}

MOPS = [{"出表日期": "1151021", "發言日期": "1151020", "發言時間": "70004", "公司代號": "2072", "公司名稱": "世紀風電",
         "主旨 ": "公告本公司名稱變更", "符合條款": "第51款", "事實發生日": "1150824", "說明": "1.事實發生日"}]


def test_news_parsers():
    from newsfeed.fetchers import parse_cnyes, parse_mops, parse_rss
    r = parse_rss(RSS)
    assert len(r) == 2 and r[0]["title"].startswith("台積電(2330)法說優於預期 & ")
    assert r[0]["summary"] == "聯發科也受惠"
    assert r[0]["published_at"] == datetime(2026, 10, 20, 12, 58, 44)
    assert r[1]["published_at"] == datetime(2026, 10, 20, 12, 0, 0)      # GMT → 台北
    c = parse_cnyes(CNYES)[0]
    assert c["url"] == "https://news.cnyes.com/news/id/6635175" and c["symbols"] == ["6770"]
    m = parse_mops(MOPS)[0]
    assert m["symbols"] == ["2072"] and m["category"] == "announcement"
    assert m["published_at"] == datetime(2026, 10, 20, 7, 0, 4) and "名稱變更" in m["title"]


def test_news_store_tagging_and_dedupe(Session, monkeypatch):
    from database.models import Stock
    from database.models_ai import NewsItem, WatchlistItem
    import newsfeed.store as st
    from newsfeed.fetchers import parse_rss
    db = Session()
    db.add_all([Stock(symbol="2330", market="TW", name="台積電"), Stock(symbol="2454", market="TW", name="聯發科"),
                WatchlistItem(symbol="2317", market="TW", name="鴻海", kind="watch")])
    db.commit()
    monkeypatch.setitem(st.FETCHERS, "rss", lambda url: parse_rss(RSS))
    src = {"id": "udn_money", "name": "經濟日報", "market": "TW", "type": "rss", "url": "x"}
    assert st.fetch_source(db, src) == {"fetched": 2, "new": 2}
    assert st.fetch_source(db, src) == {"fetched": 2, "new": 0}        # 同網址不重複存
    first = db.query(NewsItem).filter(NewsItem.url.like("%/1")).one()
    assert first.symbols == ["2317", "2330", "2454"]                   # 代號 + 公司名稱都能對上
    assert [n["title"][:3] for n in st.recent_news(db, symbol="2454", days=9999)] == ["台積電"]


def test_per_symbol_source_partial_failure(Session, monkeypatch):
    import newsfeed.store as st
    from newsfeed.fetchers import parse_rss
    db = Session()

    def fake(url):
        if url.endswith("9999"):
            raise RuntimeError("404")
        return parse_rss(RSS)[:1]

    monkeypatch.setitem(st.FETCHERS, "rss", fake)
    src = {"id": "yahoo_tw_symbol", "name": "Yahoo", "market": "TW", "type": "rss", "per_symbol": True,
           "url": "https://x/rss?s={symbol}"}
    res = st.fetch_source(db, src, ["2330", "9999"])
    assert res["errors"] == 1 and res["new"] == 1
    with pytest.raises(RuntimeError):
        st.fetch_source(db, src, ["9999"])


def test_news_sources_config_valid():
    from newsfeed.fetchers import FETCHERS
    from newsfeed.store import load_sources
    srcs = load_sources()
    assert len({s["id"] for s in srcs}) == len(srcs)
    assert all(s["type"] in FETCHERS and s["market"] in ("TW", "US") for s in srcs)
    from workers.news import build
    names = [j.name for j in build().jobs]
    assert "cnyes_tw" in names and "cleanup" in names


def test_analysis_job(Session):
    from ai_judge.context import save_bars
    from database.models_ai import AnalysisSnapshot, WatchlistItem
    from screener.store import latest_all
    from workers.analysis import job_compute
    db = Session()
    save_bars(db, "2330", _bars())
    db.add(WatchlistItem(symbol="1101", market="TW", kind="watch"))   # 沒有K線
    db.commit()
    res = job_compute(db)
    assert res["computed"] == 1 and "1101" in res["no_data"] and "TAIEX" in res["no_data"]
    assert db.query(AnalysisSnapshot).count() == 1
    job_compute(db)                                                    # 同一天重算不會重複
    assert db.query(AnalysisSnapshot).count() == 1
    assert latest_all(db)[0]["symbol"] == "2330"


def test_judge_job_without_cli(Session, monkeypatch):
    import ai_judge.providers as pv
    from workers.judge import job_watchlist
    monkeypatch.setattr(pv, "build_providers_from_env", lambda: ([], ["claude: 找不到"]))
    with pytest.raises(RuntimeError, match="沒有可用的 AI CLI"):
        job_watchlist(Session())


def test_context_includes_news(Session):
    from ai_judge.context import build_context, save_bars
    from database.models_ai import NewsItem
    db = Session()
    save_bars(db, "2330", _bars())
    db.add(NewsItem(source="cnyes_tw", market="TW", title="台積電接單滿", url="u1", symbols=["2330"],
                    published_at=datetime.now()))
    db.commit()
    ctx = build_context(db, "2330", adapter=None, fetch=False)
    assert ctx["news_7d"][0]["title"] == "台積電接單滿"
