"""離線測試：用假資料跑完整流程（不連網）。執行：python -m pytest -q"""
import json
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

import main  # noqa: E402
from jobhunter.collectors.linkedin import CollectorLinkedIn  # noqa: E402
from jobhunter.collectors.taiwan_104 import Collector104  # noqa: E402
from jobhunter.db import DB, iter_rows  # noqa: E402
from jobhunter.exchange import export_job_markdown, export_pending, import_scores  # noqa: E402
from jobhunter.filters import rule_filter  # noqa: E402
from jobhunter.notify_telegram import build_messages  # noqa: E402
from jobhunter.schema import dedup_hash  # noqa: E402

ITEM_104 = {
    "jobName": "資訊處 處長（IT Head）", "custName": "光寶科技股份有限公司", "jobAddrNoDesc": "台北市內湖區",
    "salaryLow": 150000, "salaryHigh": 9999999, "appearDate": "20261112", "description": "負責企業 IT 策略",
    "link": {"job": "https://www.104.com.tw/job/8abc1?jobsource=index_s"}, "coIndustryDesc": "電子零組件",
}
DETAIL_104 = {
    "header": {"jobName": "資訊處 處長（IT Head）"},
    "jobDetail": {"jobDescription": "1. 制定 IT 策略\n2. 帶領 30 人團隊", "salary": "月薪 150,000 元以上",
                  "addressRegion": "台北市內湖區", "addressDetail": "瑞光路"},
    "condition": {"workExp": "10年以上", "edu": "大學", "skill": [{"description": "SAP"}],
                  "language": [{"language": "英文", "ability": "精通"}]},
}
ROW_LI = {
    "id": "li-4012345678", "site": "linkedin", "job_url": "https://www.linkedin.com/jobs/view/4012345678",
    "title": "IT Head", "company": "LITE-ON Technology Corp.", "location": "Taipei City, Taiwan",
    "date_posted": "2026-11-12", "min_amount": float("nan"), "max_amount": float("nan"), "currency": None,
    "interval": None, "is_remote": False, "description": "Lead enterprise IT", "job_level": "Director",
}


@pytest.fixture
def cfg():
    return main.load_cfg(ROOT / "config" / "search_profiles.yaml")


def test_104_parse_and_detail():
    c = Collector104({"delay_seconds": [0, 0]})
    job = c.to_job(ITEM_104, "IT Head")
    assert job.job_uid == "104_8abc1" and job.salary_min == 150000 and job.salary_max is None
    assert job.posted_date == "2026-11-12"
    text = c._detail_text(DETAIL_104)
    assert "帶領 30 人團隊" in text and "SAP" in text and "英文精通" in text


def test_linkedin_row():
    job = CollectorLinkedIn({}).row_to_job(ROW_LI, "IT Head")
    assert job.job_uid == "linkedin_4012345678" and job.salary_min is None and job.location.startswith("Taipei")


def test_dedup_cross_platform(tmp_path):
    db = DB(tmp_path / "t.sqlite")
    a = Collector104({}).to_job(ITEM_104, "IT Head")
    b = CollectorLinkedIn({}).row_to_job({**ROW_LI, "title": "資訊處 處長（IT Head）", "company": "光寶科技"}, "IT Head")
    assert dedup_hash(a.company, a.title) == dedup_hash(b.company, b.title)
    assert db.upsert(a) == "new" and db.upsert(b) == "duplicate" and db.upsert(a) == "seen"
    also = json.loads(db.get(a.job_uid)["also_on"])
    assert also[0]["source"] == "linkedin"


def test_rule_filter(cfg):
    f = cfg["filters"]
    assert rule_filter({"title": "IT Head", "location": "台北市", "description": ""}, f) is None
    assert rule_filter({"title": "行銷經理", "location": "台北市"}, f)
    assert rule_filter({"title": "IT Manager", "location": "高雄市"}, f).startswith("地點")
    assert rule_filter({"title": "IT Manager", "location": "高雄市", "is_remote": True}, f) is None
    assert "韓文" in rule_filter({"title": "Security Head", "location": "Taipei", "description": "需具備韓文能力"}, f)
    assert "薪資" in rule_filter({"title": "IT Manager", "location": "台北", "salary_min": 60000, "salary_max": 80000}, f)


def test_full_flow(tmp_path, cfg, monkeypatch):
    db = DB(tmp_path / "t.sqlite")
    monkeypatch.setattr(main, "EXPORTS", tmp_path / "exports")
    monkeypatch.setattr(main, "INBOX", tmp_path / "inbox")
    (tmp_path / "inbox").mkdir()

    jobs = [Collector104({}).to_job(ITEM_104, "IT Head"),
            CollectorLinkedIn({}).row_to_job(ROW_LI, "IT Head"),
            CollectorLinkedIn({}).row_to_job({**ROW_LI, "id": "999999999", "title": "Marketing Manager",
                                              "job_url": "https://www.linkedin.com/jobs/view/999999999"}, "x")]

    class Fake:
        def __init__(self, c): pass
        def collect(self, kws): yield from jobs
        def sleep(self): pass

    monkeypatch.setitem(main.REGISTRY, "104", Fake)
    cfg["sources"] = {"104": {"enabled": True}}
    main.cmd_collect(cfg, type("A", (), {"keyword": None, "source": None})(), db)
    c = db.counts()
    assert c["PENDING_SCORE"] == 2 and c["FILTERED_OUT"] == 1
    pending = json.loads((tmp_path / "exports" / "pending_scoring.json").read_text(encoding="utf-8"))
    assert pending["count"] == 2

    scores = {"run_id": pending["run_id"], "scores": [
        {"job_uid": "104_8abc1", "grade": "A", "score": 90, "summary": "IT Head 主軸完全對應",
         "match": ["上櫃企業 IT Head"], "gaps": ["SAP 模組深度"], "direction": "主管"},
        {"job_uid": "linkedin_4012345678", "grade": "C", "score": 60, "summary": "一般", "gaps": []}]}
    (tmp_path / "inbox" / f"scores_{pending['run_id']}.json").write_text(json.dumps(scores, ensure_ascii=False), encoding="utf-8")
    main.cmd_notify(cfg, type("A", (), {"dry_run": True})(), db)
    assert db.get("104_8abc1")["status"] == "HIGH_MATCH"   # dry-run 不改成 NOTIFIED
    assert db.get("linkedin_4012345678")["status"] == "SCORED"
    msgs = build_messages(list(iter_rows(db.by_status("HIGH_MATCH"))), db.counts())
    assert "104_8abc1" in msgs[0] and "[A]" in msgs[0]

    md = export_job_markdown(db, "104_8abc1", tmp_path / "jobs").read_text(encoding="utf-8")
    assert "JD 全文" in md and "SAP 模組深度" in md
    assert db.set_status("104_8abc1", "APPLIED", note="test")
