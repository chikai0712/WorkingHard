"""job-hunter 主程式。

每日流程（Windows 工作排程器）：
  07:20  python main.py collect      抓 104＋LinkedIn → 去重 → 規則初篩 → 匯出 exports/pending_scoring.json
  07:47  Claude 排程讀 pending_scoring.json，寫 inbox/scores_<run_id>.json（見 CLAUDE_TASK.md）
  08:30  python main.py notify       匯入評分 → Telegram 推播 A/B 職缺
  週日   python main.py check-expired 檢查已推播／追蹤中的職缺是否下架

常用指令：
  python main.py status                  各狀態數量
  python main.py show [狀態] [-n 20]     列出職缺
  python main.py job <job_uid>           輸出單一職缺 Markdown（給履歷流程用）
  python main.py mark <job_uid> <狀態> [--note ...] [--resume 檔名]
  python main.py diagnose 104|linkedin   印出平台原始回應，API 改版時用
"""
from __future__ import annotations

import argparse
import json
import logging
import sys
from datetime import datetime
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))

from jobhunter.collectors import REGISTRY  # noqa: E402
from jobhunter.db import DB, iter_rows, now  # noqa: E402
from jobhunter.exchange import export_job_markdown, export_pending, import_scores  # noqa: E402
from jobhunter.filters import rule_filter  # noqa: E402
from jobhunter.notify_telegram import build_messages, send  # noqa: E402
from jobhunter.schema import STATUSES  # noqa: E402

DATA = ROOT / "data" / "jobs.sqlite"
EXPORTS = ROOT / "exports"
INBOX = ROOT / "inbox"
LOGS = ROOT / "logs"


def load_cfg(path: Path) -> dict:
    return yaml.safe_load(path.read_text(encoding="utf-8"))


def setup_logging(name: str):
    LOGS.mkdir(exist_ok=True)
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s",
                        handlers=[logging.FileHandler(LOGS / f"{name}-{datetime.now():%Y%m}.log", encoding="utf-8"),
                                  logging.StreamHandler(sys.stdout)])


def all_keywords(cfg: dict) -> list[str]:
    kws = []
    for group in (cfg.get("keywords") or {}).values():
        kws += [k for k in group if k not in kws]
    return kws


def cmd_collect(cfg, args, db: DB):
    started = now()
    stats = {"new": 0, "seen": 0, "duplicate": 0, "filtered": 0, "pending": 0}
    kws = args.keyword or all_keywords(cfg)
    for name, scfg in (cfg.get("sources") or {}).items():
        if not scfg.get("enabled") or (args.source and name not in args.source):
            continue
        col = REGISTRY[name](scfg)
        logging.info("[%s] 開始，%d 個關鍵字", name, len(kws))
        for job in col.collect(kws):
            res = db.upsert(job)
            stats[res] += 1
            if res == "new":
                reason = rule_filter(job.model_dump(), cfg.get("filters") or {})
                if reason:
                    db.set_status(job.job_uid, "FILTERED_OUT", note=reason, filter_reason=reason)
                    stats["filtered"] += 1
                else:
                    db.set_status(job.job_uid, "PENDING_SCORE", note="通過規則初篩")
                    stats["pending"] += 1
            db.commit()
    path, n = export_pending(db, EXPORTS, int(cfg.get("scoring", {}).get("max_jobs_per_run", 40)))
    db.log_run(datetime.now().strftime("collect-%Y%m%d-%H%M"), "collect", started, stats)
    db.commit()
    logging.info("完成：%s；待評分匯出 %d 筆 → %s", stats, n, path)


def cmd_notify(cfg, args, db: DB):
    st = import_scores(db, INBOX, cfg.get("scoring", {}).get("notify_grades", ["A", "B"]))
    logging.info("匯入評分：%s", st)
    rows = sorted(iter_rows(db.by_status("HIGH_MATCH")), key=lambda r: (r.get("ai_grade") or "Z", -(r.get("ai_score") or 0)))
    if not rows:
        logging.info("沒有新的 A/B 職缺，不推播")
        return
    msgs = build_messages(rows, db.counts())
    sent = send(msgs, dry_run=args.dry_run)
    if not args.dry_run and sent:
        for r in rows:
            db.set_status(r["job_uid"], "NOTIFIED", note="Telegram 推播")
        db.commit()
    logging.info("推播 %d 則訊息、%d 筆職缺", sent, len(rows))


def cmd_check_expired(cfg, args, db: DB):
    rows = list(iter_rows(db.by_status("PENDING_SCORE", "HIGH_MATCH", "NOTIFIED", "SELECTED", "RESUME_READY")))
    expired = 0
    cols = {}
    for r in rows:
        col = cols.setdefault(r["source"], REGISTRY[r["source"]]((cfg.get("sources") or {}).get(r["source"], {})))
        if col.is_expired(r):
            db.set_status(r["job_uid"], "EXPIRED", note="連結已關閉")
            expired += 1
        col.sleep()
    db.commit()
    logging.info("檢查 %d 筆，%d 筆已下架", len(rows), expired)


def cmd_status(cfg, args, db: DB):
    c = db.counts()
    for s in STATUSES:
        if c.get(s):
            print(f"{s:<14}{c[s]:>5}")


def cmd_show(cfg, args, db: DB):
    sts = [args.status] if args.status else ["HIGH_MATCH", "NOTIFIED", "SELECTED", "RESUME_READY", "APPLIED", "INTERVIEW"]
    for r in iter_rows(db.by_status(*sts, limit=args.n)):
        g = r.get("ai_grade") or "-"
        print(f"[{r['status']:<12}] {g} {r['job_uid']:<22} {r['company'][:18]:<18} {r['title'][:40]}")
        if r.get("filter_reason"):
            print(f"{'':16}排除原因：{r['filter_reason']}")


def cmd_job(cfg, args, db: DB):
    p = export_job_markdown(db, args.job_uid, EXPORTS / "jobs")
    print(p)


def cmd_mark(cfg, args, db: DB):
    fields = {"resume_file": args.resume} if args.resume else {}
    ok = db.set_status(args.job_uid, args.status.upper(), note=args.note or "手動更新", **fields)
    db.commit()
    print("已更新" if ok else f"找不到 {args.job_uid}")


def cmd_diagnose(cfg, args, db: DB):
    name = args.source_name
    col = REGISTRY[name]((cfg.get("sources") or {}).get(name, {}))
    kw = args.keyword[0] if args.keyword else "IT Manager"
    if name == "104":
        items = col._search_page(kw, 1)
        print(f"104 搜尋「{kw}」第 1 頁：{len(items)} 筆")
        if items:
            print("欄位：", sorted(items[0].keys()))
            print(json.dumps(items[0], ensure_ascii=False, indent=1)[:2000])
            job = col.to_job(items[0], kw)
            if job:
                d = col.fetch_detail(job.source_id)
                print("內頁欄位：", sorted((d or {}).keys()))
    else:
        df = col._scrape(kw)
        print(f"LinkedIn 搜尋「{kw}」：{0 if df is None else len(df)} 筆")
        if df is not None and len(df):
            print("欄位：", list(df.columns))
            print(df.head(3)[["title", "company", "location", "job_url"]].to_string())


def main():
    ap = argparse.ArgumentParser(description="CK job-hunter")
    ap.add_argument("--config", default=str(ROOT / "config" / "search_profiles.yaml"))
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("collect"); p.add_argument("--source", nargs="*"); p.add_argument("--keyword", nargs="*")
    p = sub.add_parser("notify"); p.add_argument("--dry-run", action="store_true")
    sub.add_parser("check-expired")
    sub.add_parser("status")
    p = sub.add_parser("show"); p.add_argument("status", nargs="?"); p.add_argument("-n", type=int, default=30)
    p = sub.add_parser("job"); p.add_argument("job_uid")
    p = sub.add_parser("mark"); p.add_argument("job_uid"); p.add_argument("status"); p.add_argument("--note"); p.add_argument("--resume")
    p = sub.add_parser("diagnose"); p.add_argument("source_name", choices=list(REGISTRY)); p.add_argument("--keyword", nargs="*")
    args = ap.parse_args()

    try:
        from dotenv import load_dotenv
        load_dotenv(ROOT / ".env")
    except ImportError:
        pass
    setup_logging(args.cmd)
    cfg = load_cfg(Path(args.config))
    db = DB(DATA)
    try:
        {"collect": cmd_collect, "notify": cmd_notify, "check-expired": cmd_check_expired, "status": cmd_status,
         "show": cmd_show, "job": cmd_job, "mark": cmd_mark, "diagnose": cmd_diagnose}[args.cmd](cfg, args, db)
    finally:
        db.close()


if __name__ == "__main__":
    main()
