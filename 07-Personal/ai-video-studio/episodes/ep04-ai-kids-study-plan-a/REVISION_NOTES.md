# Revision Notes: ep04-ai-kids-study-plan-a

## [2026-12-14T09:44:24] Telegram 退件回饋（job `42f050b8ec`）
- **狀態**：已修復重送審 (`resolved`，新審片卡 `f3b1df1ebf`)
- **不核准原因／修改指示**：沒有聲音（並確認先放棄雙語音軌、改為中英雙語字幕）
- **修復內容**：停止背景空轉修復程序 `35487`；移除 `episode.json`、`src/Root.tsx` 與 `YOUTUBE_PUBLISH_PACK.md` 全部雙語音軌字樣改為「中英雙語字幕」；重出封面、1080p 正片與 9:16 Shorts；以 `ffmpeg` 將正片標準化至 `-14.0 LUFS`（片頭 0–7s BGM 拉升至 `-16.8 dB`）、Shorts 標準化至 `-14.2 LUFS`，加上 `-movflags +faststart`；重傳 Google Drive 並推播新審片卡 `f3b1df1ebf`。
