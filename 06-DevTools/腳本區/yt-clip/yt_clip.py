#!/usr/bin/env python3
"""
yt_clip.py — 截取 YouTube 影片片段 / 截圖

依賴：yt-dlp、ffmpeg
  macOS:  brew install yt-dlp ffmpeg

用法：
  # 1) 截取片段（時間格式：秒數、MM:SS、HH:MM:SS 皆可）
  python3 yt_clip.py clip URL -s 1:23 -e 2:45
  python3 yt_clip.py clip URL -s 1:23 -e 2:45 -q 1080 -o my_clip

  # 只要音訊（mp3）
  python3 yt_clip.py clip URL -s 0:30 -e 1:00 --audio

  # 2) 在指定時間點截圖（可多個）
  python3 yt_clip.py shot URL -t 0:10 1:05 2:30

  # 3) 批次：從清單檔讀取，每行「URL 開始 結束 [輸出名稱]」，# 開頭為註解
  python3 yt_clip.py batch clips.txt

輸出預設放在 ./output/
"""
import argparse
import re
import shutil
import subprocess
import sys
from pathlib import Path

OUT_DIR = Path("output")


def need(tool):
    if not shutil.which(tool):
        sys.exit(f"[錯誤] 找不到 {tool}，請先安裝：brew install {tool}")


def check_url(url):
    if re.search(r"(?:v=|youtu\.be/|shorts/|live/)[\w-]{11}(?:[&?#]|$)", url):
        return
    if re.search(r"/(channel|c|user)/|/@", url):
        sys.exit("[錯誤] 這是頻道網址，請點開要截取的那支影片，複製影片網址（含 watch?v=...）")
    sys.exit(f"[錯誤] 不是有效的 YouTube 影片網址：{url}\n"
             "       格式應為 https://www.youtube.com/watch?v=xxxxxxxxxxx 或 https://youtu.be/xxxxxxxxxxx")


def to_seconds(t: str) -> float:
    parts = [float(p) for p in str(t).strip().split(":")]
    if len(parts) > 3:
        raise ValueError(f"時間格式錯誤：{t}")
    sec = 0.0
    for p in parts:
        sec = sec * 60 + p
    return sec


def fmt(sec: float) -> str:
    h, rem = divmod(int(sec), 3600)
    m, s = divmod(rem, 60)
    return f"{h:02d}{m:02d}{s:02d}"


def run(cmd):
    print("▶", " ".join(cmd))
    r = subprocess.run(cmd)
    if r.returncode != 0:
        sys.exit(f"[錯誤] 指令失敗（exit {r.returncode}）")


def clip(url, start, end, quality=1080, name=None, audio=False, out_dir=OUT_DIR):
    s, e = to_seconds(start), to_seconds(end)
    if e <= s:
        sys.exit("[錯誤] 結束時間必須大於開始時間")
    out_dir.mkdir(parents=True, exist_ok=True)
    base = name or f"%(title).60B_{fmt(s)}-{fmt(e)}"
    tmpl = str(out_dir / f"{base}.%(ext)s")

    cmd = ["yt-dlp", "--no-playlist", "--download-sections", f"*{s}-{e}",
           "-o", tmpl]
    if audio:
        cmd += ["-f", "bestaudio/best", "-x", "--audio-format", "mp3"]
    else:
        cmd += ["-f", f"bv*[height<={quality}]+ba/b[height<={quality}]/b",
                "--merge-output-format", "mp4",
                "--force-keyframes-at-cuts"]  # 精準切點（會重新編碼切點附近）
    cmd.append(url)
    run(cmd)


def shot(url, times, quality=1080, out_dir=OUT_DIR):
    out_dir.mkdir(parents=True, exist_ok=True)
    # 取得直連影像串流網址，ffmpeg 直接 seek 擷取單張，不必下載整支影片
    r = subprocess.run(["yt-dlp", "--no-playlist", "-g", "-f",
                        f"bv*[height<={quality}]/b[height<={quality}]/b", url],
                       capture_output=True, text=True)
    if r.returncode != 0 or not r.stdout.strip():
        sys.exit(f"[錯誤] 取得串流失敗：{r.stderr.strip()}")
    stream = r.stdout.strip().splitlines()[0]
    vid = re.search(r"(?:v=|youtu\.be/|shorts/)([\w-]{11})", url)
    vid = vid.group(1) if vid else "video"
    for t in times:
        sec = to_seconds(t)
        out = out_dir / f"{vid}_{fmt(sec)}.png"
        run(["ffmpeg", "-y", "-loglevel", "error", "-ss", str(sec),
             "-i", stream, "-frames:v", "1", str(out)])
        print(f"  ✓ {out}")


def batch(listfile, quality=1080, audio=False):
    lines = Path(listfile).read_text(encoding="utf-8").splitlines()
    jobs = [l.split() for l in lines if l.strip() and not l.strip().startswith("#")]
    for i, parts in enumerate(jobs, 1):
        if len(parts) < 3:
            print(f"[略過] 第 {i} 筆格式不完整：{parts}")
            continue
        url, s, e = parts[:3]
        name = parts[3] if len(parts) > 3 else None
        check_url(url)
        print(f"\n=== [{i}/{len(jobs)}] {url} {s}~{e} ===")
        clip(url, s, e, quality, name, audio)


def main():
    ap = argparse.ArgumentParser(description="截取 YouTube 影片片段 / 截圖")
    sub = ap.add_subparsers(dest="cmd", required=True)

    c = sub.add_parser("clip", help="截取片段")
    c.add_argument("url")
    c.add_argument("-s", "--start", required=True, help="開始時間，例 1:23")
    c.add_argument("-e", "--end", required=True, help="結束時間，例 2:45")
    c.add_argument("-q", "--quality", type=int, default=1080, help="最高解析度（預設 1080）")
    c.add_argument("-o", "--output", help="輸出檔名（不含副檔名）")
    c.add_argument("--audio", action="store_true", help="只輸出 mp3 音訊")

    s = sub.add_parser("shot", help="指定時間點截圖")
    s.add_argument("url")
    s.add_argument("-t", "--times", nargs="+", required=True, help="時間點，可多個")
    s.add_argument("-q", "--quality", type=int, default=1080)

    b = sub.add_parser("batch", help="從清單檔批次截取")
    b.add_argument("listfile")
    b.add_argument("-q", "--quality", type=int, default=1080)
    b.add_argument("--audio", action="store_true")

    a = ap.parse_args()
    if a.cmd in ("clip", "shot"):
        check_url(a.url)
    need("yt-dlp"); need("ffmpeg")
    if a.cmd == "clip":
        clip(a.url, a.start, a.end, a.quality, a.output, a.audio)
    elif a.cmd == "shot":
        shot(a.url, a.times, a.quality)
    else:
        batch(a.listfile, a.quality, a.audio)


if __name__ == "__main__":
    main()
