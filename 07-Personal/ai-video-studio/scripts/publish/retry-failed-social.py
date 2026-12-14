#!/usr/bin/env python3
"""Retry today's partial_failed Threads & Facebook Page posts after Meta API recovery."""
from __future__ import annotations

import datetime as dt
import json
import subprocess
import sys
import time
from pathlib import Path

from common import PROJECT_ROOT, get_py_bin, read_json, run_json_step, update_json, utf8_subprocess_env

PUBLISH_DIR = Path(__file__).resolve().parent
JOBS_PATH = PROJECT_ROOT / ".auth" / "pending-jobs.json"


def now_iso() -> str:
    return dt.datetime.now().isoformat(timespec="seconds")


def check_whoami(cmd: list[str]) -> dict:
    proc = subprocess.run(
        cmd,
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        env=utf8_subprocess_env(),
        timeout=45,
    )
    if proc.returncode != 0:
        raise RuntimeError((proc.stderr or proc.stdout or f"exit {proc.returncode}").strip()[-800:])
    out = (proc.stdout or "").strip()
    start = out.find("{")
    return json.loads(out[start:]) if start >= 0 else {"stdout": out}


def main() -> None:
    py_bin = get_py_bin()
    target_date = sys.argv[1] if len(sys.argv) > 1 else dt.date.today().isoformat()

    print(f"🔍 Step 1: 驗證 Meta (Threads + Facebook 粉專) API 恢復狀態...", flush=True)
    threads_ok = False
    fb_ok = False
    try:
        t_me = check_whoami([py_bin, str(PUBLISH_DIR / "post-threads.py"), "--whoami"])
        print(f"  ✅ Threads API 正常：{json.dumps(t_me, ensure_ascii=False)}", flush=True)
        threads_ok = True
    except Exception as exc:
        print(f"  ❌ Threads API 仍異常：{exc}", flush=True)

    try:
        f_me = check_whoami([py_bin, str(PUBLISH_DIR / "post-facebook.py"), "--whoami"])
        print(f"  ✅ Facebook 粉專 API 正常：{json.dumps(f_me, ensure_ascii=False)}", flush=True)
        fb_ok = True
    except Exception as exc:
        print(f"  ❌ Facebook 粉專 API 仍異常：{exc}", flush=True)

    if not threads_ok and not fb_ok:
        raise SystemExit("❌ Threads 與 Facebook API 兩邊目前皆尚未恢復，停止補發。")

    jobs = read_json(JOBS_PATH, {})
    targets = []
    for jid, job in jobs.items():
        if not isinstance(job, dict):
            continue
        created = str(job.get("created_at", ""))
        started = str(job.get("publish_started_at", ""))
        if target_date not in created and target_date not in started:
            continue
        if job.get("status") != "partial_failed":
            continue
        steps = job.get("steps") or {}
        need_threads = threads_ok and isinstance(steps.get("threads"), dict) and steps["threads"].get("ok") is False
        need_fb = fb_ok and isinstance(steps.get("facebook"), dict) and steps["facebook"].get("ok") is False
        if need_threads or need_fb:
            targets.append((jid, job, need_threads, need_fb))

    if not targets:
        print(f"✅ {target_date} 沒有需要補發的 partial_failed 任務。", flush=True)
        return

    print(f"\n🚀 Step 2: 找到 {len(targets)} 集待補發任務（目標日期：{target_date}）", flush=True)
    summary = []

    for idx, (jid, job, need_threads, need_fb) in enumerate(targets, 1):
        ep_id = job.get("episode_id", jid)
        ep_json = job.get("episode_json", "")
        yt_url = job.get("youtube_url") or (job.get("steps", {}).get("youtube", {}) or {}).get("url", "")
        print(f"\n[{idx}/{len(targets)}] 補發 {ep_id} (job_id={jid}, yt={yt_url})", flush=True)
        ep_rec = {"job_id": jid, "episode_id": ep_id, "youtube_url": yt_url, "threads": None, "facebook": None}

        if need_threads:
            print("  🧵 發布 Threads 9:16 短片＋自回連結...", flush=True)
            try:
                res = run_json_step(
                    [py_bin, str(PUBLISH_DIR / "post-threads.py"), ep_json, "--youtube-url", yt_url],
                    timeout=480,
                )
                print(f"  ✅ Threads 成功：{json.dumps(res, ensure_ascii=False)}", flush=True)
                ep_rec["threads"] = {"ok": True, "result": res}

                def _mark_t(data: dict) -> None:
                    j = data.get(jid)
                    if isinstance(j, dict):
                        j.setdefault("steps", {})["threads"] = {"ok": True, "result": res, "at": now_iso()}
                        if all(
                            isinstance(v, dict) and v.get("ok") is True
                            for v in j["steps"].values()
                        ):
                            j["status"] = "published"

                update_json(JOBS_PATH, {}, _mark_t)
            except Exception as exc:
                print(f"  ❌ Threads 失敗：{exc}", flush=True)
                ep_rec["threads"] = {"ok": False, "error": str(exc)[-500:]}

        if need_fb:
            print("  📘 發布 Facebook 粉專 Reels＋首則留言連結...", flush=True)
            try:
                res = run_json_step(
                    [py_bin, str(PUBLISH_DIR / "post-facebook.py"), ep_json, "--youtube-url", yt_url],
                    timeout=480,
                )
                print(f"  ✅ Facebook 粉專成功：{json.dumps(res, ensure_ascii=False)}", flush=True)
                ep_rec["facebook"] = {"ok": True, "result": res}

                def _mark_f(data: dict) -> None:
                    j = data.get(jid)
                    if isinstance(j, dict):
                        j.setdefault("steps", {})["facebook"] = {"ok": True, "result": res, "at": now_iso()}
                        if all(
                            isinstance(v, dict) and v.get("ok") is True
                            for v in j["steps"].values()
                        ):
                            j["status"] = "published"

                update_json(JOBS_PATH, {}, _mark_f)
            except Exception as exc:
                print(f"  ❌ Facebook 粉專失敗：{exc}", flush=True)
                ep_rec["facebook"] = {"ok": False, "error": str(exc)[-500:]}

        summary.append(ep_rec)
        if idx < len(targets):
            print("  ⏳ 間隔 8 秒避免 Meta 速率限制...", flush=True)
            time.sleep(8)

    print("\n================ 補發總結 ================", flush=True)
    print(json.dumps(summary, ensure_ascii=False, indent=2), flush=True)


if __name__ == "__main__":
    main()
