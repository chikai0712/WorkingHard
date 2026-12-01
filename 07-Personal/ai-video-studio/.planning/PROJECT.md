# Project: AI Video Studio（程式化技術影片製作工作坊）

## 定位與目標

以 **Video-as-Code（Remotion + React + TypeScript）** 建立可重複使用的技術／資安 YouTube 頻道自動化製片系統，大幅減少 5 分鐘「即時資安快訊 + 原理動畫 + 實作排查 + 維運經驗」影片的手動剪輯成本。

## 視覺設計規範（Light / Technical Explainer）

- **風格定位**：簡潔明亮技術簡報風（對標 ByteByteGo / Stripe Docs / Apple Keynote 淺色系）
- **解析度與幀率**：`1920 x 1080`（16:9）、`30 fps`
- **色彩系統**：
  - 背景主色：`#F8FAFC`（Slate 50）搭配極淡網格紋理與 `#FFFFFF` 卡片
  - 文字主色：`#0F172A`（Slate 900），次要說明 `#475569`（Slate 600）
  - 警示／漏洞紅：`#DC2626`（Critical / OOM / UAF / 風險標註）
  - 技術／架構藍：`#2563EB`（HTTP / PHP Core / 資訊節點）
  - 安全／修補綠：`#059669`（Patched / Verified / 緩解措施）
  - 注意／提醒琥珀：`#D97706`（Warning / EOL / Workaround）
- **字體棧**：`PingFang TC`, `Noto Sans TC`, `-apple-system`, `sans-serif`；程式碼與指令使用 `JetBrains Mono`, `SF Mono`, `Menlo`, `monospace`

## 製作工作流（Audio-First + 資料驅動）

1. 撰寫 5 分鐘口播逐字稿（`episodes/<ep>/SCRIPT.md`）與結構化分鏡資料（`episodes/<ep>/episode.json`）
2. 錄製旁白音檔（`voiceover.mp3`）與實作片段錄影（`demo-*.mp4`）
3. 使用 Whisper 產出 `.srt`，透過 `scripts/srt-to-captions.mjs` 轉換為 `captions.json` 並自動對齊字幕
4. 在 Remotion Studio 即時預覽微調秒數與標註框，最後一鍵輸出 1080p MP4

## 首集主題（EP01）

- **主題**：PHP2Shell 深度解析（`CVE-2026-109618` / `CVE-2026-109619`）
- **片長**：約 5 分鐘（300 秒）
- **涵蓋重點**：事件快訊（CVSS 9.2、影響 PHP 5.4–8.5、AI 參與挖洞）→ OOM `longjmp()` 與 PHP-FPM Worker UAF 雙漏洞動畫拆解 → 實作排查／升版／緩解／重啟 Worker 示範 → 藍隊與維運實戰經驗
