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

---

## Phase 5: 大眾向 AI 資訊通用視覺引擎升級 ✅
**Goal**: 將 `ai-video-studio` 從單一資安專題泛化為可重複量產「繁體中文＋台灣口語、面向大眾／科技小白」的零額外費用 Remotion 影片工廠
- [x] 05-01: 新增 6 大大眾科普通用元件（`BeforeAfterSplit`、`AnalogyStage`、`PhoneChatMockup`、`ImpactMeterCard`、`MythVsFactCard`、`KenBurnsEvidenceLayer`）、1.5 秒微片頭（`MicroBumper`）與封面合成器（`ThumbnailCanvas`）
- [x] 05-02: 實作轉場音效（`scripts/generate-sfx.py` 產製 4 個免版權 SFX）與 BGM 自動閃避（Audio Ducking），並新增 9:16 `ShortsVideo` 豎版自動切片 Composition
- [x] 05-03: 建立 Headless Chrome 網頁證據自動截圖腳本（`scripts/capture-evidence.mjs`），提供 YPP 合規的真實畫面證據層

## Phase 6: Audio-First 多 Agent 質檢閘門管線 ✅
**Goal**: 落地「確定性程式碼閘門＋雙獨立 AI 審查官（Rubric 評分卡＋`max_retries=2` 熔斷）」自動化品管系統
- [x] 06-01: 建立確定性閘門腳本 `scripts/qa-gates.py`（Gate 1A 腳本字數／術語／AI 套話正則、Gate 2 `ffprobe` 響度／靜音與語速異常偵測、Gate 3A `episode.json` 結構與資產檢查）
- [x] 06-02: 建立獨立審查官 Rubric 規格（`pipeline/rubrics/mom-test-critic.md` 與 `pipeline/rubrics/visual-qa-critic.md`）與 `generate-qwen-tts.py` 靜音微片頭相容支援

## Phase 7: EP02 大眾向 AI 資訊端到端成片實戰 ✅
**Goal**: 以「2 個輕量人工確認點（3 選 1 題材＋成片抽看）」完整跑通 Phase 5–6 管線，產出首支大眾 AI 資訊成片套組
- [x] 07-01: 完成 Stage 0 熱點採集（選定 Meta 免費 AI 代理人 Muse 登台）→ Stage 1 編劇＋Gate 1A（0 錯誤）＋Gate 1B 老媽測試審查（初審 79 分攔截 6 項問題 → 修正後複審 **96/100** 通過）
- [x] 07-02: 完成 Stage 2 Audio-First 本地 `anchor.wav` 聲紋克隆配音（2 分 58 秒零重試）＋Gate 2／Gate 3A 全數通過 → Stage 3–4 生成 4 張 3D 視覺與封面素材
- [x] 07-03: 完成 Stage 5 `remotion still` 關鍵幀視覺質檢（Gate 3B 攔截並修清 5 處排版裁切與 S06 孤行）→ Stage 6 輸出 1080p 橫版正片 MP4、9:16 Shorts 切片、1280×720 封面圖與 YouTube 上架文字包

---

## Phase 8: 互動架構指南 HTML ＋ 固定片頭片尾動畫 ＋ EP02 10 分鐘實戰設定教學版 ✅
**Goal**: 交付完整影音工廠架構互動式 HTML 手冊；建置全頻道永久複用的「固定片頭動畫」與「按讚訂閱開小鈴鐺固定片尾動畫」；將 EP02 升級為 ~10 分鐘《Muse from Meta 手把手設定與 5 大必開實戰功能》完整教學片
- [x] 08-01: 產出完整互動式 HTML 流程架構手冊（`docs/pipeline-architecture.html`，含全流程拓樸、本機與雲端／Web AI 模型清單、可一鍵複製之雙審查官 Prompt 與指令手冊）
- [x] 08-02: 實作全頻道固定片頭動畫（`ChannelIntro.tsx`，3.5s）與固定片尾動畫（`ChannelOutro.tsx`，12.3s，含按讚👍／訂閱／小鈴鐺🔔搖晃點擊動畫與雙片尾推薦框），以及互動式步驟設定教學元件（`TutorialStepCard.tsx`）
- [x] 08-03: 深度調研 Muse from Meta 實戰設定流程，升級 `capture-evidence.mjs` 為原生 Node 24 CDP 實抓 Meta 官方介面截圖（`real-meta-muse.png`、`real-meta-muse-features.png`），撰寫 ~10 分鐘（3,005 字）手把手設定與 5 大必開功能教學腳本，通過 Gate 1A ＋ Gate 1B 審查（初審 76 分修清 12 項 → 複審 **94/100**）
- [x] 08-04: 完成 Audio-First 本地配音（9 分 25 秒零重試）、Gate 2/3A/關鍵幀視覺抽檢，輸出最終 ~10 分鐘 1080p MP4（`out/ep02-meta-muse-10min-tutorial.mp4`）、獨立固定片頭（`out/channel-intro-fixed.mp4`）、獨立固定片尾（`out/channel-outro-fixed.mp4`）與完整章節上架包

---

## Phase 9: EP02 實機真截圖＋防個資外洩深化＋雲端審核自動發布管線 ✅
**Goal**: (1) 取得 Muse 網頁／桌面版真實操作截圖並補齊「防個資上傳與資料外洩」完整防禦設定教學，將固定片頭置於 00:00 開頭重出 EP02；(2) 建立 Google Drive 上傳 → Telegram 手機按鈕審核（Cloudflare Tunnel Webhook ＋ Polling 備援） → 自動發布 YouTube 10 分鐘長片 ＋ Threads 短介紹導流管線
- [x] 09-01: 建置零明文密碼持久化登入（`npm run auth:muse`）與 PII 自動模糊遮罩，實機擷取 9 張繁體中文 `muse.ai` 真實操作介面截圖（`資料控制項`、`瀏覽器寫入與上傳權限`、`權限一律詢問`、`連接器`、`身分與記憶`、`核可工具`、`空間與設定選單`、`主畫面排定任務`）並視覺確認零個資外洩
- [x] 09-02: 升級 EP02 10 分鐘教學片至 v2（10 分 01 秒 / 17 幕）：00:00 固定片頭直出（「十分鐘讓你了解最新的 AI」）＋ 新增完整防個資外洩 2 關（`S05` 關掉協助改善 AI 模型與重設 Muse ＋ `S05B` 鎖死上傳檔案／憑證為詢問＋一律詢問＋清理身分記憶）＋ 換入 6 張實機截圖與動態紅框標註 ＋ 3 張 3D 情境插畫 ＋ 結尾 4 鍵固定片尾（按讚／訂閱／分享／小鈴鐺），全數通過 Gate 1A/2/3A 與 10 張關鍵幀視覺質檢並完成 1080p 渲染（`out/ep02-meta-muse-10min-tutorial.mp4`，91.7 MB）
- [x] 09-03: 實作並驗證 Google Drive 審片匣自動上傳（已實傳 EP02 v2 至 `AI-Video-Studio-審片匣`）、Telegram 審核機器人（支援 HTML 安全跳脫＋Cloudflare Tunnel Webhook＋Polling 備援）、YouTube Data API v3 與 Threads Graph API 導流發文腳本（並同步更新 `docs/pipeline-architecture.html` 與 `YOUTUBE_PUBLISH_PACK.md`）
- [x] 09-04: 設計並定案 **`AI 條條通 (@ai條條通)`** 官方頻道品牌視覺套組（M2 橫向 180° 翻轉莫比烏斯光帶 × 閃電 Logo），產出可直接上傳 YouTube Studio 之 `public/branding/` 完整資產（`800×800` 大頭貼、`2560×1440` 極簡橫幅封面、`150×150` 影片浮水印與透明底 Logo）
