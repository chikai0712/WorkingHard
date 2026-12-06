# Roadmap: AI Video Studio

## Phase 1: 規格設計與 EP01 完整 5 分鐘分鏡腳本 ✅
**Goal**: 建立專案架構規格、EP01（PHP2Shell）完整 5 分鐘逐字口播稿與資料驅動分鏡 `episode.json`
- [x] 01-01: 建立專案 `.planning/`（PROJECT / ROADMAP / STATE）並於根目錄索引註冊
- [x] 01-02: 撰寫 `episodes/ep01-php2shell/SCRIPT.md`（完整 5 分鐘口播逐字稿、分鏡表、錄屏清單）
- [x] 01-03: 建立 `episodes/ep01-php2shell/episode.json`（完整 10 幕時間軸、字幕與視覺參數）

## Phase 2: Remotion 明亮技術簡報風元件庫建置 ✅
**Goal**: 建立可重複套用於未來各集影片的 Remotion 專案與核心視覺元件
- [x] 02-01: 初始化 Remotion + TypeScript 專案與共用主題系統（`theme.ts`、`types.ts`）
- [x] 02-02: 實作共用外框與章節條（`ExplainerLayout.tsx`、`SubtitleBar.tsx`）
- [x] 02-03: 實作資安快訊與修補矩陣元件（`NewsAlertCard.tsx`、`KeyMetricsCard.tsx`、`PatchMatrixCard.tsx`）
- [x] 02-04: 實作 PHP2Shell 雙漏洞原理解說 SVG 動畫（`OomLongjmpDiagram.tsx`、`WorkerUafDiagram.tsx`、`ExploitChainCard.tsx`）
- [x] 02-05: 實作實作演示與錄影包裝元件（`TerminalShowcase.tsx`、`DemoVideoFrame.tsx`、`ChecklistCard.tsx`、`OutroSummaryCard.tsx`）
- [x] 02-06: 串接 `EP01-PHP2Shell-Full`（5 分鐘）與單幕預覽 Compositions，並附 `scripts/srt-to-captions.mjs` 字幕轉換工具

## Phase 3: 靜態圖與預覽渲染驗證 ✅
**Goal**: 執行 TypeScript 編譯檢查與實際渲染關鍵畫面，視覺驗收排版、中文字體與動畫對齊
- [x] 03-01: 安裝依賴並通過 `tsc --noEmit`
- [x] 03-02: 使用 `remotion still` 渲染 5 張關鍵分鏡截圖並完成視覺檢查與 SVG 細節修正
- [x] 03-03: 撰寫 `README.md` 完整操作手冊

## Phase 4: EP01 音檔／3D 視覺整合與成片輸出 ✅
**Goal**: 鎖定台灣男主播聲線、整合 BGM 與 3D 餐廳場景圖，並渲染最終 1080p MP4 成片
- [x] 04-01: 使用者提供台灣男聲參考音檔，透過 `Qwen3-TTS 1.7B Base` 完成全 12 幕聲音複製並校正「鑰匙」發音
- [x] 04-02: 呼叫本機 ComfyUI `ACE-Step 1.5 Turbo` 生成 90s BGM，並用 `FLUX.2 Klein 4B` 生成 3 張皮克斯 3D 餐廳劇場圖搭配 Ken Burns 動態運鏡
- [x] 04-03: 輸出正式 1080p 30fps 成片 `out/ep01-php2shell.mp4`（22.7 MB，2 分 23 秒）
