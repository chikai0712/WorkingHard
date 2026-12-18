---
name: ai-video-production
description: >-
  End-to-end production runbook and mandatory quality standards for the
  `07-Personal/ai-video-studio` faceless YouTube AI tutorial & Shorts factory.
  Activate whenever creating a new episode, processing a Telegram-selected daily
  AI topic (`.auth/selected-topic.json`), fixing a rejected video from Telegram
  feedback (`.auth/revision-requests.json`), or upgrading video animations,
  bilingual subtitles, privacy/anti-charge guides, and YouTube SEO packaging.
---

# AI Video Production Skill（大眾向 10 分鐘 AI 實戰教學＋9:16 動態雙語 Shorts）

本 Skill 彙整 `07-Personal/ai-video-studio` 實戰淬鍊出的所有影片製作鐵律、品質閘門與雲端審片閉環。**每次製作新集數、套用 Telegram 每日選題、或修復退件成片時，必須完整遵守以下 9 大原則。**

---

## 1. 頻道定位與語音規範（Audio-First）

* **官方頻道名稱與專屬 Logo**：**`AI 條條通`**（`@ai條條通`，官方透底 Logo 位於 `public/branding/logo-transparent-1024x1024.png`、頭像 `youtube-avatar-800x800.png`、橫幅 `youtube-banner-2560x1440.png`）。專屬 ∞⚡ Logo 已內建於所有元件（封面、`00:00` 動態大封面開場、固定片頭、正片左上角徽章、4 鍵動態片尾與 9:16 Shorts），每集必保持品牌一致。
* **受眾定位**：一般大眾與科技小白（不露臉、不用真人原聲、零生硬工程術語）。
* **語言與口語**：**繁體中文＋台灣日常口語**。嚴禁大陸用語（如「三連、靠譜、彈窗、早八、一搜、流量」），嚴禁誇大或未驗證承諾（如「十秒搞定、保證自動刷卡」）。
* **鎖定聲線與跨平台 TTS 鐵律**：
  * **macOS Apple Silicon**：使用本機 MLX `Qwen3-TTS-12Hz-1.7B-Base-8bit`（`scripts/generate-qwen-tts.py`，零雲端配音費），**純聲紋向量模式**：僅傳 `--ref-audio public/voices/anchor.wav`，**絕不傳 `--ref-text`**（避免 ICL 模式滲漏參考檔尾字）。
  * **Windows PC**：因 MLX 僅支援 Apple Silicon，Windows 環境自動改用免費免顯卡台灣男聲神經語音 **`scripts/generate-tts-windows.py`**（Microsoft Edge Neural `zh-TW-YunJheNeural`，同樣支援 `--only` 與 100% 保留雙語 `en` 欄位）。
  * **Audio-First 先配音定秒數**：先生成每幕 `audio/SXX.mp3` 鎖定精準 `durationSec` 與每句 `startSec/endSec`，再將畫面動畫與移動紅框對齊到精準秒數。
  * **統一跨平台配音指令**：直接執行 `npm run tts:auto -- episodes/<slug>/episode.json`（單幕微調加 `--only S05C`），由 `scripts/run.mjs` 依作業系統自動分流（macOS Apple Silicon 走 MLX `voice_clone`，Windows 走免費免顯卡 `edge-tts` `zh-TW-YunJheNeural`），兩版皆永久保留字幕 `en` 欄位！

---

## 2. 固定頻道結構：8 段教學與評測留存架構（v2.0，平實自然口吻）

> 完整填空模板、60 秒刪減原則與發布前 8 項檢查表詳見：`07-Personal/ai-video-studio/pipeline/templates/shock-then-calm-template.md`。
> **⚠️ 語氣鐵律（CK 核定）**：標題、口播台詞、字幕、轉場字卡與社群貼文**一律禁止出現「潑冷水」「三盆冷水」「先震撼後冷靜」等刻意套路詞彙**！介紹優點、使用限制、隱私與費用時一律用正常、平實、好懂的方式描述（例如「使用前要注意的 3 個限制」「隱私、畫質與費用提醒」）。

**開拍前強制先填 6 格（寫入 `episode.json` 之 `preflight` 物件，並通過 `--gate preflight`）：**
* `product`（主角）、`oldPain`（舊痛點）、`maxNumber`（最大數字）、`demos.{extreme, daily, pro}`（3 示範）、`realCase`（1 真人／有感案例，嚴禁硬編）、`threeLimits.{privacy, barrier, cost}`（3 個客觀限制：隱私安全、平台門檻、費用額度）。**填不出最大數字或真人案例，就先不要拍！**

**八段黃金節奏 × A／B／C 視覺三分法：**
1. **`00:00` 動態大封面（`cover-billboard`，2.5s）＋ 第 1 段結果式開場（`broll-hook`＋`heroOverlay`，前 3 秒）**：
   * 前 3 秒嚴禁問候、自我介紹或放長片頭！直接上最強 A 類寫實 POV 畫面＋超大螢幕字 **`[最大數字] + [一句結果]`**，口播直接講清工具名與核心功能。
2. **第 2 段示範蒙太奇（`broll-hook` 快切＋`micro-bumper` 1.6s 黑底白字章節卡，~20%）＋ 極速固定片頭（`channel-intro`，3.5–4.5s）**：
   * 用畫面證明、不用形容詞！依 **日常 → 進階 → 專業** 快切推進，每個示範螢幕字精簡 **4–8 字**；接著切入「**十分鐘讓你了解最新的 AI**」M2 Logo 固定片頭。
3. **第 3 段情感／真人案例（`broll-hook`／`phone-chat` `variant: 'lockscreen'`，~10%）**：
   * 講具體人物如何完成原本做不到的事（無真人案例時改寫最容易被忽略的痛苦情境，絕不編造）；手機鎖屏通知彈出配 `ding.mp3`。
4. **第 4 段原理解釋（`analogy-stage`，~10%）**：
   * 用生活化比喻把技術翻譯成畫面；**每出現一個英文專有名詞，下一句立刻中文解釋**。
5. **第 5 段數字驗證（`benchmark-proof`，~15%）**：
   * **最多兩組硬數字**：① 舊版 A → 預設 B → 最強 C 三段對比（標來源）；② 真實任務時間（配生活化比喻）vs 新工具時間 ➜ 倍數＋準確度不掉。
6. **第 6 段延伸功能＋控制感（`tutorial-step` 實機截圖＋`focusSteps` 移動紅框，~10%）**：
   * 手把手教怎麼設定、直接照抄的口語指令，並明確說明「想中斷／接管怎麼操作、高風險動作如何先暫停確認」。
7. **第 7 段使用限制與安全費用提醒（`cold-water` 元件＋實機隱私設定頁，~20%）**：
   * **固定順序：1️⃣ 隱私／安全風險 → 2️⃣ 平台／方案門檻 → 3️⃣ 費用／額度說明**，平實講清楚優缺點與注意事項，必須講進正片，不可只藏在文案（畫面上不寫「潑冷水／三盆冷水」）。
8. **第 8 段趨勢收尾＋具體互動問題（`channel-outro`＋`discussionPrompt`，~10%）＋ 9:16 60 秒精簡 Shorts（`ShortsVideo.tsx`）**：
   * 給觀眾一句能轉述的趨勢判斷＋**具體到能立刻留言回答的問題**（嚴禁「以上就是今天內容」）＋4 鍵動態片尾（👍按讚→▶訂閱→↗分享→🔔小鈴鐺）＋雙推薦框。
   * **9:16 Shorts 刪減原則**（`< 60s`）：保留「第 1 段鉤子＋2 個示範＋1 組數字＋2 個限制＋結尾問題」，刪掉完整原理與第二組數字。

**A／B／C 視覺三分法鐵律：**
* **A 類（寫實情境 B-Roll）**：第一人稱 POV 手部視角（零人臉、零文字、零 Logo、明亮商業光感），透過 `BrollHookScene.tsx` 播圖運鏡或無縫替換 Kling 3.0／Veo 3.1 5 秒 MP4。
* **B 類（右下角圓形吉祥物 `MascotOverlay.tsx`）**：永久複用 `public/mascot/mascot-{explain,surprise,think,warn}.jpg`（深藍帽 T＋黃閃電徽章，圓形漫畫框零綠幕溢色、浮於雙語字幕與 YouTube 浮水印上方、說話時黃圈律動、`cold-water` 自動切 `warn`、片頭片尾轉場自動退場）。
* **C 類（含中文字動畫）**：一律由 Remotion 程式化渲染（`MicroBumper`、`PhoneChatMockup` 鎖屏、`BenchmarkProofCard`、`ColdWaterCard`、`TutorialStepCard`），絕不交給影片模型生成中文字。

---

## 3. 反靜態／反簡報鐵律（Anti-PPT Motion Standard）

> **絕對禁止任何靜態截圖或畫面停留不動超過 6～8 秒！**

製作每幕畫面時，必須依場景類型套用對應動態設計：

* **實機操作頁（`TutorialStepCard.tsx`）**：
  * **必用真實登入截圖或實錄短片**（透過 `npm run auth:muse` 持久化登入＋`--mask-pii` 自動模糊所有個資、Email、電話、卡號與頭像，並人工視覺確認 **0 個資外洩**）。
  * **使用 `focusSteps` 動態移動紅框**（不要用靜止單一 `focusBox`）：紅框必須隨旁白講到的項目平滑滑移（例如先框「協助改善 AI 模型」→ 游標點擊藍色開關**變成灰色 OFF＋綠色已關閉徽章** → 講到重設時**平滑向下滑移框住「重設 Muse」** → 結尾彈出 4 格紅盾警示卡），必要時於同幕內自動換頁切換多張實機截圖（如 `瀏覽器` → `權限` → `身分記憶`）。
  * **空白區疊加實體互動動畫**：若實機截圖中央有大片留白（如空的「空間／資料夾」畫面），必須疊加與旁白同步的動態視覺（如 `soulPreview`、`animatedFolders` 實體資料夾依序彈出與游標點開、`motionStory` 防山寨打叉對比與三端同步動畫）。
  * **全片右側步驟自動輪播亮框**：`EpisodeVideo.tsx` 必傳 `sceneFrames` 給 `TutorialStepCard` 與 `AnalogyStage`，讓右側步驟 `01 → 02 → 03` 隨進度自動輪流亮起 `▶ 重點說明` 光暈框。
* **原理比喻頁（`AnalogyStage.tsx`）**：
  * 不可只放靜態 3D 圖！必須搭配持續浮動運鏡、環繞任務氣泡（配 `pop.mp3`）、狀態 HUD（如休眠不掉電指示）與右側原理卡片輪播亮框。
* **聲音層次**：
  * 轉場必加 `sfx/whoosh.mp3`，點擊／彈出加 `sfx/pop.mp3`，完成／重點加 `sfx/ding.mp3`，BGM 啟用說話時自動閃避（Audio Ducking `0.08` vs `0.15`）。

### 3B. 中段紀實短片穿插鐵律（Documentary Cutaway Standard，EP10 起預設啟用）

> **徹底消除「整支片都在唸簡報、唸稿」的感覺：單一簡報卡片畫面連續停留不超過 12–15 秒，中段每幕必穿插 1～2 段寫實紀實短片！**

* **雙層穿插元件（`CutawayOverlay.tsx`）**：任何場景皆可在 `SceneConfig` 加上 `cutaways: [{ startSec, endSec, videoPath, imagePath, label, layout: 'fullscreen' | 'pip' }]`（全幅紀實切入預設疊在 `ExplainerLayout` 之上、`MascotOverlay` 與雙語 `SubtitleBar` 之下，不中斷講解與字幕閱讀）。
* **全自動實拍短片抓取（`scripts/fetch-broll-clips.py`）**：
  * 優先透過免費商用無版權 **Pexels Video API**（`PEXELS_API_KEY`）與備援 **Pixabay Video API**（`PIXABAY_API_KEY`）自動抓取真人 16:9 寫實紀實短片，並自動以 FFmpeg 統一規格為 1080p 30fps 靜音 H.264（`+faststart`）存於 `public/episodes/<slug>/broll/*.mp4`。
  * 查核指令：`npm run broll:check`；批次抓取：`npm run broll:fetch -- --manifest episodes/<slug>/broll-manifest.json`。
  * **零重複素材鐵律（Gate-3A 自動攔截）**：同一集影片內**嚴禁將同一段 B-Roll 實拍影片或同源截圖在前後不同幕重複播放**（每段素材全集只用一次），且不同幕應交錯切換不同畫面與表達方式（實拍紀實、實機操作、數據圖表、卡片互動交錯），避免畫面重複感。
  * 整集目標配比：**寫實紀實短片／POV 畫面（40%–50%）× 關鍵圖卡與實機設定畫面（50%–60%）交錯快切**；若當下尚未設定 API Key 或特殊比喻找不到實拍，則自動退回寫實無字 POV 靜圖＋動態運鏡（`push-in`／`handheld`）補位。

---

## 4. AI 工具安全與風險避坑必備三防線（Safety-First Chapters）

凡製作 AI Agent、瀏覽器自動化或雲端助理教學，**必須實拍介面並包含完整防禦章節**：

1. **防對話訓練與清空資料**：實機指出關閉「協助改善 AI 模型／資料訓練」開關，並示範一鍵清空／重設位置，列明 4 類絕不上傳之高危個資（銀行帳密、證件掃描、公司機密合約、私人醫療報表）。
2. **防擅自上傳檔案與外洩**：實機示範瀏覽器寫入／刪除權限（填入憑證、下載檔案、上傳檔案全鎖定「詢問」）、外部連接器與網站存取設為「一律詢問」、以及定期檢視／刪除 AI 記憶檔。
3. **防盜刷信用卡與重大出包**：實機直擊「數位錢包／付款方式」（建議保持空白、絕不綁主力高額信用卡，只讓 AI 給購買連結自己結帳）、「預先核可購買」清查歸零、「安全儲存空間」禁存網銀／券商／電商一鍵付款密碼，以及 Gmail 等外部串接先給「唯讀」防誤刪誤寄。

---

## 5. 100% 中英對照雙語字幕鐵律（Bilingual Subtitles）

* **全覆蓋零遺漏**：無論 10 分鐘長片或 9:16 豎版 Shorts，**每一條 `captions` 物件都必須同時包含 `text`（繁體中文）與 `en`（精簡自然英文翻譯）**。
* **排版規範**：
  * 繁中在上（粗體白字＋亮黃 `**關鍵字**`）、英文在下（精簡 1 行內、淺灰白 `#CBD5E1`＋同步亮黃重點）。
  * 保持位於底部安全區（不與上方截圖卡片、底部進度條或手機 Shorts UI 重疊）。
* **腳本稽核**：渲染前必以腳本斷言 `missing_en == []`。

---

## 6. YouTube SEO × 搜尋意圖命名規則（務實精簡版）

每集必產出 `episodes/<slug>/YOUTUBE_PUBLISH_PACK.md`（由 `scripts/publish/common.py` 自動解析送交 YouTube Data API v3）：

* **主標題 3 大鐵律（CK 核定）**：
  1. **工具名放最前面**：開頭前 1–12 字必寫具體工具或產品名稱（如 `Meta Muse Video 2`、`ChatGPT`、`Google Gemini`、`Claude`、`NotebookLM`、`OpenAI Skydive`），讓有興趣的觀眾搜得到。絕不用 `【教學】`、`ep01`、`倒數 15 天`、`先震撼後冷靜` 浪費首字權重。
  2. **禁用情緒詞與內部框架術語**：嚴禁把腳本結構詞或空洞情緒詞寫進公開標題（**禁寫：`先震撼後冷靜`、`三盆冷水`、`全網震撼`、`太誇張`、`眼睛快廢了` 等沒人會搜尋的字眼**）。「先震撼、後冷靜」只用於片內節奏，絕不可外露到標題或選題切角。
  3. **精簡直白、聚焦搜尋意圖（建議 22–36 字，最長不超過 42 字）**：只講「**工具名 + 核心功能／教學重點（教設定、教資安、省時用法、小技巧、免費領取、改變生活）**」，不加多餘的 `【中英雙語字幕】`、`（AI 條條通）` 尾綴灌水。
     * 好範例：`Meta Muse 必學 5 個安全小技巧！保住隱私不外洩、防誤刷信用卡`（頻道最高觀看實證）
     * 好範例：`Meta Muse Video 2 教學：30 秒有聲 AI 影片設定、小技巧與隱私提醒`
     * 好範例：`ChatGPT 隱私設定教學：必關 6 個開關，防對話外洩與盜刷`
* **標配組件**：
  * **三層標題分工**：① YouTube 公開主標題嚴守上述「工具名＋精簡實用」規則；② 社群文案首句寫入 `## 📣 貼文文案`（由 `scripts/publish/common.py` 自動推送 Threads／FB，FB 自動零外連放首則留言）；③ 搜尋 Hashtag（`#[品牌] #[產品] #[核心關鍵字] #[平台] #AI條條通`）。
  * **超高點擊「大廣告海報風」封面（`ThumbnailCanvas.tsx`，`variant: 'ad-poster'`）**：**嚴禁黑底簡報條列風與小字**！必用 `1280×720` 放射狀亮藍金光海報底＋鮮明大主視覺＋頂部金底黑字 **`⚡ AI 條條通`** 招牌＋右上角斜貼紅黃促銷貼紙（如 `免費AI必看!`）＋中央微傾斜超大兩行主標（第 1 行 `152px–178px` 亮藍大數字＋電光黃粗黑描邊；第 2 行 `108px` 紅底黃框白字大廣告橫幅）＋底部 1 條簡明副標（`fit-content` 不超框、保留右下角給 YouTube 片長標籤）。
  * **Telegram 送審必附封面預覽圖與「✏️ 修改標題」按鈕**：`telegram-approval-bot.py --send` 自動先透過 `sendPhoto` 傳送真實封面圖到手機，再送審片按鈕卡片（可於核准前直接在 Telegram 修改標題；上架後亦可用 `/retitle` 或 `npm run title:update` 修改 YouTube 線上標題）。
  * 另附 **3 組 A/B 測試備選標題**（同樣遵守工具名開頭、精簡零情緒詞原則，供 YouTube Studio Test & Compare 使用）。
  * **簡介前 2 行置頂中英核心關鍵字**＋完整 **YouTube Key Moments 精準章節時間軸**＋可直接複製的置頂留言指令＋`#Hashtags`。
  * **`## 🏷️ 15 組中英雙語 SEO 標籤（Tags）`**：15 個中英雙語高搜尋量標籤（逗號分隔）。

---

## 7. 確定性品管閘門與視覺抽檢（Quality Gates）

渲染正式 MP4 前必須全數通過：

1. **Gate 0（開拍前 6 格＋發布前 8 項檢查表）**：`scripts/qa-gates.py --gate preflight <episode.json>`（強制檢查 `preflight` 6 格、前 3 秒無自介＋有數字、三盆冷水與價格在片內講出、結尾具體留言問題、100% 雙語字幕）。
2. **Gate 1A（腳本）**：`scripts/qa-gates.py --gate script <episode.json>`（字數上限 3,400 字、零大陸腔、零錯誤）。
3. **Gate 1B（老媽測試＋先震撼後冷靜審查官）**：依據 `pipeline/rubrics/mom-test-critic.md` 審查事實準確性、發布前 8 項檢查與大眾易懂度（目標 ≥ 90/100）。
4. **Gate 2（音訊）**：`scripts/qa-gates.py --gate audio <episode.json>`（全場語速 4.5–5.8 字/秒、0 異常長靜音）。
5. **Gate 3A（結構）＋ TypeScript**：`scripts/qa-gates.py --gate schema <episode.json>` 與 `tsc --noEmit`（0 錯誤）。
6. **視覺抽檢（關鍵幀 `remotion still`）**：先 `npx remotion bundle`，再對每個新動畫／新截圖／雙語字幕渲染關鍵幀 PNG 並用 `read_file` 實看確認：**紅框精準對齊目標按鈕、標籤不裁切、雙語字幕與圓形吉祥物不重疊、零 PII 個資外洩**。
7. **成片抽幀驗證**：MP4 渲染完畢後以 `ffprobe`＋`ffmpeg` 抽檢片頭、中段關鍵畫面與片尾確認無誤。

---

## 8. 雲端審片、退件自動清理與回饋修復閉環

* **送審**：`npm run publish:review`（`scripts/publish/submit-for-review.py`）自動上傳成片＋封面至 Google Drive `AI-Video-Studio-審片匣`，並推播互動按鈕卡片到 Telegram `@ck_video_review_bot`。
* **核准上架與四管齊下全自動分發**：開啟 `npm run publish:bot`（Cloudflare Tunnel Webhook）或 `npm run publish:bot:polling`；於 Telegram 點「✅ 核准公開」即自動一次完成 **4 大管道**：
  1. **YouTube 正片**（含標題／簡介／章節／15 標籤／含 M2 Logo 大廣告海報封面）
  2. **YouTube Shorts**（自動同步上傳 9:16 雙語 `*-shorts.mp4`，簡介第 1 行置頂正片連結站內導流）
  3. **Threads 短影片**（暫存 Drive 轉直連 URL → `media_type=VIDEO` 發 9:16 雙語短影片 → 發布後秒刪 Drive 暫存 → 自動自回第 2 則附 YouTube 連結防限流）
  4. **Facebook 粉專 Reels**（自動上傳 9:16 短片或大封面圖，正文 0 外連，延遲 45 秒自動於第一則留言附 YouTube 連結）
  * **上傳成功後立即自動刪除 Google Drive 審片檔與本機長片 MP4**（保留 `*-shorts.mp4` 與封面供社群導流），避免佔用雲端與硬碟空間。
* **退回重修自動清理＋回饋收錄**：
  * 於 Telegram 點「❌ 退回重修」時，Bot 會**立即刪除 Google Drive 雲端審片檔＋刪除本機成片 MP4**，並跳出強制回覆框請使用者輸入不核准原因。
  * 回覆文字會自動存入 `.auth/revision-requests.json` 與 `episodes/<episode_id>/REVISION_NOTES.md`。
  * 當使用者回到 Antigravity 說「**讀取 Telegram 退件原因幫我修復重出**」時：讀取 `.auth/revision-requests.json` 中 `status == "pending_fix"` 的工單 → 精準修復對應幕次與元件 → 通過 Gate 與視覺抽檢 → 重出並重新送審，將該工單標記 `resolved`。

---

## 9. 每日 5 大熱門 AI 話題自動選題與產片啟動

* **推播每日 5 題**：執行 `npm run topics:daily`（`scripts/publish/daily-ai-topics.py --send`），或在 Telegram 直接傳 `/topics`，抓取台灣與國際最新 AI 新聞 RSS，篩出最受大眾歡迎的 **Top 5 實戰選題**推送 5 按鈕卡片。
* **使用者點選後**：Bot 會將選定題目寫入 `.auth/selected-topic.json` 與 `episodes/NEXT_TOPIC_BRIEF.md`。
* **啟動製作**：當使用者說「**照我 Telegram 選好的話題產出下一集影片**」時：
  1. 讀取 `.auth/selected-topic.json` 與 `episodes/NEXT_TOPIC_BRIEF.md`。
  2. 深度查證該工具的真實功能、台灣可用性、隱私與防盜刷設定，並透過持久化瀏覽器截圖取得真實繁中介面（`--mask-pii`）。
  3. 完整執行本 Skill 第 1～8 節流程，產出 10 分鐘雙語教學片＋9:16 動態雙語 Shorts＋YouTube SEO 上架包，並自動送審至 Google Drive 與 Telegram。
