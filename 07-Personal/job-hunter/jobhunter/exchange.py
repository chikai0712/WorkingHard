"""和 Claude 交換資料：匯出待評分職缺、匯入評分結果、匯出單一職缺給履歷流程。"""
from __future__ import annotations

import json
from datetime import datetime
from pathlib import Path

from .db import DB, iter_rows

GRADES = ("A", "B", "C", "D", "E", "F")


def export_pending(db: DB, out_dir: Path, limit: int) -> tuple[Path, int]:
    rows = list(iter_rows(db.by_status("PENDING_SCORE", limit=limit)))
    run_id = datetime.now().strftime("%Y%m%d-%H%M")
    jobs = [{
        "job_uid": r["job_uid"], "source": r["source"], "title": r["title"], "company": r["company"],
        "location": r["location"], "is_remote": bool(r["is_remote"]), "salary": r["salary_raw"],
        "posted_date": r["posted_date"], "url": r["url"], "also_on": r.get("also_on") or [],
        "description": (r["description"] or "")[:6000],
    } for r in rows]
    out_dir.mkdir(parents=True, exist_ok=True)
    path = out_dir / "pending_scoring.json"
    path.write_text(json.dumps({"run_id": run_id, "created_at": datetime.now().isoformat(timespec="seconds"),
                                "count": len(jobs), "jobs": jobs}, ensure_ascii=False, indent=1), encoding="utf-8")
    return path, len(jobs)


def import_scores(db: DB, inbox: Path, notify_grades: list[str]) -> dict:
    """讀 inbox/scores_*.json，寫回資料庫；處理過的檔案改名為 .done。"""
    stats = {"files": 0, "scored": 0, "high": 0, "skipped": 0}
    for f in sorted(inbox.glob("scores_*.json")):
        data = json.loads(f.read_text(encoding="utf-8"))
        for s in data.get("scores", []):
            uid, grade = s.get("job_uid"), str(s.get("grade", "")).upper()[:1]
            row = db.get(uid)
            if not row or grade not in GRADES or row["status"] not in ("PENDING_SCORE", "SCORED", "HIGH_MATCH"):
                stats["skipped"] += 1
                continue
            status = "HIGH_MATCH" if grade in notify_grades else "SCORED"
            db.set_status(uid, status, note=f"grade={grade}",
                          ai_grade=grade, ai_score=int(s.get("score") or 0), ai_summary=s.get("summary", ""),
                          ai_match=json.dumps(s.get("match", []), ensure_ascii=False),
                          ai_gaps=json.dumps(s.get("gaps", []), ensure_ascii=False),
                          ai_direction=s.get("direction", ""))
            stats["scored"] += 1
            stats["high"] += status == "HIGH_MATCH"
        f.rename(f.with_suffix(".json.done"))
        stats["files"] += 1
    db.commit()
    return stats


def export_job_markdown(db: DB, job_uid: str, out_dir: Path) -> Path:
    """把單一職缺輸出成 Markdown，給 resume-from-jd 流程當 JD 輸入。"""
    row = db.get(job_uid)
    if not row:
        raise SystemExit(f"找不到職缺 {job_uid}")
    r = next(iter_rows([row]))
    out_dir.mkdir(parents=True, exist_ok=True)
    p = out_dir / f"{job_uid}.md"
    lines = [
        f"# {r['company']}｜{r['title']}", "",
        f"- job_uid：{r['job_uid']}", f"- 來源：{r['source']}　{r['url']}",
        f"- 地點：{r['location']}{'（可遠端）' if r['is_remote'] else ''}", f"- 薪資：{r['salary_raw'] or '未提供'}",
        f"- 刊登日：{r['posted_date'] or '未知'}",
    ]
    if r.get("ai_grade"):
        lines += [f"- AI 評分：{r['ai_grade']}（{r['ai_score']}）　建議方向：{r.get('ai_direction') or '—'}",
                  f"- 摘要：{r.get('ai_summary') or ''}",
                  "- 符合：" + "；".join(r.get("ai_match") or []),
                  "- 缺口：" + "；".join(r.get("ai_gaps") or [])]
    lines += ["", "## JD 全文", "", r["description"] or "（無內文，請開連結）"]
    p.write_text("\n".join(lines), encoding="utf-8")
    return p
