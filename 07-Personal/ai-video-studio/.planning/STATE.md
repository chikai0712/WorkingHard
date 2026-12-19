# State: AI Video Studio

## Current Phase
- **Phase**: Phase 9 — 100% Complete（全自動影音工廠端到端實戰全線通關：`goodday.02270909@gmail.com` 專屬 Google Drive 審片匣 ➜ Telegram 背景監聽 ＋ 每日 09:00 5 大 AI 話題排程 ➜ YouTube `AI 條條通 (@ai條條通)` 公開上架＋自訂封面 `https://youtu.be/fIqwgBrZFFI` ➜ Threads `@goodday.02270909` 自動導流發文 `Post ID 18126852704056801` ＋ 自動清空間）
- **Status**: Complete

## Log

### [2026-12-19 19:33] — 建立 EP15（Claude 日常 6 大用法＋幫小孩整理考卷）完整藍圖、排入置頂並推播至 Telegram
- **Phase**: Phase 9（EP15 企劃定案與跨電腦排程就緒）
- **Status**: Queued（預定於新 Mac 上線後製作）
- **Done**:
  - 撰寫完整製作藍圖 `episodes/blueprints/ep15-claude-daily-guide.md`（核定主標題：`Claude 日常必學 6 大用法！30 秒設定、記憶搬家、幫小孩整理考卷到 Gmail 秘書`，含開拍前 6 格、12 幕 v2.0 分鏡、家長「拍考卷整理錯題＋出舉一反三複習卷 PDF」可直接照抄指令、免費 vs 付費與 3 大安全紅線）
  - 寫入 `.auth/pinned-topics.json`（`pinned_id=ep15-claude-daily-guide`）置頂第 1 題，並推播新版 Top 5 卡片至 Telegram（`batch_id=cf809503`）
  - 順手更新 `scripts/macos/pack-credentials.sh` 一併打包 `.auth/topic-batches.json`，確保到新 Mac 還原後直接點選剛推送的 `batch_id=cf809503` 按鈕也能立刻接軌開工
- **Next**: 在舊 Mac 跑 `npm run mac:pack-creds` 打包憑證傳至新 Mac，新 Mac 跑完 `mac:setup` ＋ `mac:deploy` 後，直接到 Telegram 點 `1️⃣ 選這題` 開拍 EP15！
- **Blocker**: 無。

### [2026-12-18 15:34] — 完成新 Mac 一鍵搬家、環境安裝、模型預下載與開機常駐套件（`scripts/macos/`）並推送至 GitHub
- **Phase**: Phase 9（macOS 跨機遷移與一鍵部署套件）
- **Status**: Complete
- **Done**:
  - **建立完整 `scripts/macos/` 一鍵遷移套件**：
    - `setup-mac.sh` ＋ 雙擊啟動器 `1-安裝環境與下載模型.command`：自動裝齊 Homebrew、Git、Node LTS、Python 3.11、FFmpeg、Cloudflared、Claude Code CLI、`.venv`、Apple Silicon `.venv-mlx`、預下載 `Qwen3-TTS-12Hz-1.7B-Base-8bit` 模型、Remotion Headless Chrome 與 `typecheck`
    - `bootstrap-mac-pipeline.sh` ＋ 雙擊啟動器 `2-還原憑證並啟動開機流程.command`：自動還原加密憑證包（`chmod 600`）、全平台連線健檢（YouTube／Threads／Facebook／B-Roll／雙 AI 引擎）、設定原生 macOS LaunchAgent 開機常駐（或 TCC 保護目錄自動退回 `nohup`）、發送 Telegram 上線測試通知
    - `pack-credentials.sh`／`unpack-credentials.sh`：AES-256 加密打包／還原 `.env.local` 與 `.auth/*.json`（絕不入 Git）
    - `manage-mac-bot.sh`（`install|start|stop|restart|status|logs|uninstall`）與 `MAC_MIGRATION_GUIDE.md`
  - **消除硬編碼路徑**：修正 `scripts/publish/install-bot-autostart.sh` 改為動態偵測 `PROJECT_ROOT`，並於 `package.json` 新增 `mac:setup`／`mac:deploy`／`mac:pack-creds`／`mac:bot:*` 捷徑指令
  - **驗證通過**：8 支 shell 腳本 `bash -n` 跑了 8／共 8 通過、`npm run typecheck` 0 錯誤，並將全數開發與遷移套件推送至 `origin/feat/ai-video-studio-pinned-topics-ep04`
- **Next**: CK 在舊 Mac 跑 `npm run mac:pack-creds` 打包憑證傳至新 Mac，再於新 Mac `git clone` 並依序執行兩支 `.command` 腳本即可直接上線！
- **Blocker**: 無。

### [2026-12-18 11:42] — 完成 EP14（`ep14-lauren-tan-ai-trust`）大眾白話版完整長片＋9:16 雙語短影音＋大廣告封面＋送審完成
- **Phase**: Phase 9（EP14 全規格產片與送審）
- **Status**: Complete（待 CK 於 Telegram 核准公開）
- **Done**:
  - **一手資料＋YouTube＋GitHub 開源查證**：查證 Lauren Tan（`@poteto`）289 萬觀看演講《All Code Is Slop (Except Mine)》、前 Netflix／Meta React Compiler／Cursor／SpaceXSI Grok Bot 實績（個人單月 3,000 PR／團隊 11,000 PR／回滾率 ~0.5%）與 4 大開源作品（`hiring-without-whiteboards` ★54.3K、`how` ★1,191、`noodle` ★1,006、`pstack` 與 `verification-skill-example` ★319）
  - **全套零重複視覺素材（`public/episodes/ep14-lauren-tan-ai-trust/`）**：
    - 6 段不重複 1080p Pixabay 紀實 B-Roll（`coding-night-laptop.mp4`、`rocket-space-launch.mp4`、`garden-weeds-pruning.mp4`、`factory-quality-check.mp4`、`team-dashboard-screen.mp4`、`security-padlock-office.mp4`）
    - 3D Pixar「花園除草效應」分屏圖（`garden-analogy.jpg`）＋高質感主視覺（`thumbnail-hero.jpg`、`trust-pyramid.jpg`）
    - 3 張零個資 GitHub 公開實拍畫面（`real-ui/poteto-github-profile.png`、`poteto-noodle-repo.png`、`poteto-verify-repo.png`），紅框精準對齊每一個開源專案
  - **Audio-First 配音與 4 道品管閘門全過**：
    - 本機 MLX `Qwen3-TTS-12Hz-1.7B-Base-8bit` 鎖定 `anchor.wav` 合成 9 幕雙語旁白（`311.65s`）
    - `Gate 0 (Preflight)` / `Gate 1A (Script)` / `Gate 2 (Audio: 跑了 9／共 9 幕通過，語速 4.86–5.52 字/秒)` / `Gate 3A (Schema)` / `tsc --noEmit` / 5 張關鍵幀視覺抽檢全數通過（並於抽檢時修正重複「來源：」與雙引號細節）
  - **正式產出（`ffprobe` 驗證通過）**：
    - 完整長片：`out/ep14-lauren-tan-ai-trust.mp4`（`1920x1080`，`05:12` / `311.62s`，`88.7 MB`）
    - 9:16 雙語短影音：`out/ep14-lauren-tan-ai-trust-shorts.mp4`（`1080x1920`，`53.91s`，`5.3 MB`）
    - 大廣告海報封面：`out/ep14-lauren-tan-ai-trust-thumbnail.png`（`1280x720`，`1.1 MB`）
    - YouTube SEO 上架包：`episodes/ep14-lauren-tan-ai-trust/YOUTUBE_PUBLISH_PACK.md`
  - **送審完成（未自動公開）**：
    - Google Drive 審片匣：`https://drive.google.com/file/d/1qkw2nQX3fjp51niLckAfp7z3wWnugwiH/view?usp=drivesdk`
    - Telegram 審核卡片已推播：`job_id=7c91282456`
- **Next**: 等待 CK 於手機 Telegram 預覽核准公開（核准後自動四平台發布並清空間）。
- **Blocker**: 無。

### [2026-12-18 11:22] — `ep13` 送審完成並將產片引擎切回 `auto`（優先 Antigravity）
- **Phase**: Phase 9（產片引擎切換完成）
- **Status**: Complete
- **Done**:
  - 確認 Claude Code 背景任務 `run_id=9550e455`（`ep13-muse-video2-walkthrough`）已順利完成並送審（`exit_code=0`，`job_id=5033f46803`，Drive 預覽連結已推播至 Telegram）
  - 依 CK 指示於跑完後立刻將 `.auth/agent-state.json` 切回 `auto`（優先使用 **Antigravity**，僅在無法啟動或額度用完時才自動備援 Claude Code）並經 `agent_engine.py --check` 驗證雙引擎皆正常就緒
- **Next**: 下一集選題起會優先喚醒 Antigravity 製作；CK 可於手機 Telegram 預覽並核准 `ep13`。
- **Blocker**: 無。

### [2026-12-18 10:25] — 全面升級每日 AI 選題引擎（近 7 天真熱門＋真實媒體來源＋去重去「開關」套話）
- **Phase**: Phase 9（選題引擎品質大幅升級）
- **Status**: Complete
- **Done**:
  - **消除「Google News」標籤與補齊多媒體直連源（`scripts/publish/daily-ai-topics.py`）**：
    - 解析 RSS `<source>` 與標題尾端媒體名，真實顯示媒體名稱＋發布日期（如 `電腦王阿達 · 12/18`、`TechCrunch · 12/17 · 🔥2家熱議`），絕不再寫 `Google News`
    - 新增 `電腦王阿達`、`T客邦`、`INSIDE 硬塞`、`Hacker News AI 熱門`（按真實票數篩近 7 天），移除失效 404 feed
  - **拔除重複「權限與安全開關」套話**：
    - 修正 `extract_tool_name()` 改抓標題首位具體 AI 產品名（優先於母公司名），不再把 Gemini 新聞誤標成 Meta Muse
    - 重寫 10 類情境式切角（對話做 App／正面評比／AI 影片／生圖修圖／免費領取／語音學習／硬體升級／真資安事件／代理實戰／新功能開箱）並加入批次內切角去重鎖，只有真正資安新聞才提資安自保
  - **強制近 7 天時效＋多媒體熱議加權＋品牌多樣性＋`/want` 嚴格相關過濾**：
    - 強制依 `<pubDate>` 過濾超過 7 天舊聞，近 48 小時給予新鮮度加分；同事件多媒體報導自動聚類加權 `🔥N家熱議` 並合併重複改寫
    - 每日 Top 5 強制「同品牌最多 1 則」＋溫和降權已拍過舊主題；`topic_prefs.py` 偏好權重上限收斂至 `±6` 避免舊口味綁架本週熱點
    - 修復 `--want` 相關性判斷，把 `meta / muse / ai代理` 等泛品牌字與「具體主題詞」拆開，避免搜「靠對話生成 App」卻塞進無關的舊 Muse 資安／免費文
  - **驗證通過**：`py_compile` ＋ 單元測試跑了 5／共 5 通過 ＋ 今日實況 `--dry-run` 驗證 0 錯誤、0 筆 Google News、0 筆「開關」、5/5 皆為近 7 天不同品牌熱門 AI 題目
- **Next**: CK 可直接在 Telegram 按「🔄 重新抓一批」體驗全新近 7 天熱門 Top 5 選題卡片。
- **Blocker**: 無。

### [2026-12-17 14:20] — 全頻道 17 支 YouTube 線上標題批次改名完成 ＋ 永久禁用「潑冷水／先震撼後冷靜」套路用語 ＋ EP12 平實自然版重出送審（`job_id=768ec539de`）
- **Phase**: Phase 9（EP12 Meta Muse Video 2 全線產片送審＋標題健檢／CLI 批次改名／Telegram `/retitle` 與審核卡改名功能＋自然平實口吻規範化）
- **Status**: Complete（17 支 YouTube 線上標題已更新，EP02 爆款與 EP04 Shorts 完整保留；EP12 清淨版已送審待 CK 於 Telegram 核准公開；下一集從 EP13 接續）
- **Done**:
  - **標題與內容語氣規範永久化**：
    - 寫入大腦教訓（`youtube-title-seo`、`script-tone`）並更新 `.agents/skills/ai-video-production/SKILL.md`、`pipeline/templates/shock-then-calm-template.md`、`src/components/ColdWaterCard.tsx`（改為 `⚠️ 注意 01` 與 `重點提醒`）與 `scripts/qa-gates.py`（Gate-1A 自動攔截 `潑冷水`、`三盆冷水`、`先震撼`、`後冷靜`）
    - 修復 `scripts/publish/daily-ai-topics.py`（新增 `extract_tool_name()` 與精簡搜尋導向 `suggest_angle()`，中英相鄰邊界正則修正）
  - **新增「修改標題」功能（CLI ＋ Telegram 雙端）並完成全頻道改名**：
    - 新增 `scripts/publish/update-youtube-title.py`、`scripts/publish/upload_gdrive_helper.py`（`youtube_manage` / `youtube.force-ssl`）、`scripts/publish/upload-youtube.py`（Shorts 標題清理）、`package.json`（`auth:youtube:edit`、`title:list`、`title:update`）
    - 升級 `scripts/publish/telegram-approval-bot.py`（審核卡 `✏️ 修改標題`＋`/retitle` 線上改名）並以 PID 重啟背景 Bot（PID `76787`）
    - 單元測試 `scripts/publish/test_title_tools.py`（跑了 7／共 7 通過）、`py_compile`（跑了 5／共 5 通過）
    - 完成 `youtube.force-ssl` 一次性授權並**批次更新全部核准的 17 支 YouTube 線上標題＋本機 11 集檔案**（保留簡介、標籤與語系；EP02 長片／Shorts 與 EP04 Shorts 完整不動）
  - **完成 EP12（`ep12-meta-muse-video-2`）平實自然＋0 重複素材＋多元版型版重出並送審**：
    - 全集清除所有「潑冷水／三盆冷水／先震撼後冷靜」字樣，並升級 `scripts/qa-gates.py` Gate-3A 自動攔截跨幕重複實拍素材（同步寫入大腦 `broll-dedup` 與 `SKILL.md` 第 3B 節）
    - 全片 9 段實拍素材（`film-camera`、`video-editing`、`phone-creator`、`cinema-director`、`product-shoot`、`storyboard-desk`、`studio-sound`、`cost-calc`、`motion-city`）每段只出現 1 次零重複；`S04` 改為 `phone-chat` 對話互動版型與 `S03` 錯開；`tsc --noEmit`（1／1）、Gate 0／1A／2（8／8 幕）／3A（13／13 幕）0 錯與視覺抽檢全過
    - 正式產出（`-14.0 LUFS`、48kHz AAC、`+faststart`）：`out/ep12-meta-muse-video-2.mp4`（`03:24`）、`out/ep12-meta-muse-video-2-shorts.mp4`（`56.2s`，`6.8 MB`）、`out/ep12-meta-muse-video-2-thumbnail.png`（`1280×720`）
    - 已刪舊版 Drive 審片檔並重新送審：Google Drive（`https://drive.google.com/file/d/1YBRspq4MPeJ9nRIqLVa5OiCADR4SPTYr/view?usp=drivesdk`）＋ Telegram 審片卡（`job_id=ffaeddae67`，舊卡已自動作廢）
- **Next**: 等待 CK 於手機 Telegram 預覽核准公開 EP12；下一集從 **EP13** 接續。
- **Blocker**: 無。

### [2026-12-16 20:48] — 完成 EP11（`ep11-google-free-ai`）Google 免費送 1 年 AI（12/31 截止）＋非學生 3 大神器全套成片並送審（`job_id=deb42a94f6`）
- **Phase**: Phase 9（EP11 端到端全自動產片與送審——全程 0 彈窗、Framework v2.0《先震撼、後冷靜》＋ 6 段 Pixabay 真人實拍紀實短片穿插＋Shorts 原生實拍影片支援）
- **Status**: Complete（待 CK 於手機 Telegram 審核核准公開；下一集從 EP12 接續）
- **Done**:
  - **2026/12 一手事實查證與完整企劃（`episodes/ep11-google-free-ai/`）**：
    - 查證 2026/12/31 截止之台灣大專生免費 1 年 **Google AI Plus**（原價 NT$165/月、一年省 NT$1,980、含 2 倍 Gemini 額度＋Gemini Omni＋400 GB Google One 空間；美版為 AI Pro 5 TB；須用個人 `@gmail.com`＋SheerID 驗證 `.edu.tw` 或學生證並綁卡，領完可防自動續訂扣款）
    - 補齊一般非學生大眾 0 元免綁卡 3 大神器（**NotebookLM**、**Google AI Studio**、**Gemini Live**）與《先震撼、後冷靜》固定順序三盆冷水（AI Studio/Gemini 預設改善產品與人工審查風險 ➜ 限大專在學＋個人 Gmail＋地區差異 ➜ 綁卡到期自動月扣 NT$165 與 400GB 塞滿停約影響 Gmail 收信）
  - **6 段 Pixabay 免費 1080p 真人實拍紀實短片＋Shorts 引擎升級**：
    - 透過 `scripts/fetch-broll-clips.py --manifest` 一次抓齊並轉碼 6 段 1920×1080 30fps 靜音紀實短片（`student-laptop`、`campus-study`、`office-notes`、`coding-desk`、`working-coffee`、`credit-card`），覆蓋開場雙幕 `S01`/`S02` 與中段 `S03`/`S04`/`S06` 全幅實拍穿插，徹底消除簡報感
    - 升級 `src/ShortsVideo.tsx` 原生支援播放 `broll-hook` 的 `clip.videoPath`（`<OffthreadVideo muted />`，100% 向下相容舊集 `imagePath`），讓 9:16 短影音同步展現真實動態實拍畫面
    - 產出無字 3D Pixar 封面主視覺 `thumbnail-hero.jpg`，並沿用零個資繁中官方實拍（EP03/EP06）與四表情吉祥物
  - **Audio-First 配音＋全品質閘門通過**：
    - MLX `Qwen3-TTS` 鎖定 `anchor.wav` 一次零重試合成 8 幕旁白（`03:44`）；全閘門通過：`tsc --noEmit`（跑了 1／共 1 通過）、`Gate-0-Preflight`（跑了 1／共 1 通過，0 錯 0 警）、`Gate-1A-Script`（1,069 字 0 錯 0 警）、`Gate-2-Audio`（跑了 8／共 8 幕 0 錯 0 警 0 長靜音）、`Gate-3A-Schema`（跑了 13／共 13 幕 0 錯）、`missing_en == []`、發布包解析（主標題＋15 標籤＋FB 正文 0 外連）、封面＋6 張關鍵幀＋正片 2 幀與 Shorts 抽幀視覺驗收全數通過
  - **正式產出（`-14.0 LUFS` 標準化、48kHz AAC、`+faststart`）**：
    - 1080p 正片：`out/ep11-google-free-ai.mp4`（`57.7 MB`，`03:44.50`）
    - 9:16 雙語 Shorts：`out/ep11-google-free-ai-shorts.mp4`（`6.89 MB`，`54.90s`，`S01 + S02 + S08` 真人實拍動態版）
    - 大廣告海報封面：`out/ep11-google-free-ai-thumbnail.png`（`1280×720`）
    - YouTube SEO 上架包＋獨立成標社群貼文：`episodes/ep11-google-free-ai/YOUTUBE_PUBLISH_PACK.md`
  - **雲端送審完成**：Google Drive 審片匣（`https://drive.google.com/file/d/1xHCdi5TjGZmOp0iHGfG92teayUKK-fsm/view?usp=drivesdk`）＋ Telegram 審片卡（`job_id=deb42a94f6`）
- **Next**: 等待 CK 於手機 Telegram 預覽核准公開 EP11（一鍵四平台連發）；下一集從 **EP12** 接續。
- **Blocker**: 無。

### [2026-12-16 09:31] — 完成 EP10（`ep10-openai-skydive`）OpenAI Skydive 首發實戰集數——《先震撼、後冷靜》Framework v2.0＋Pixabay 紀實穿插全線通關並送審！
- **Phase**: Phase 9（EP10 OpenAI Skydive 端到端產片與送審，首支完整採用 Framework v2.0 引擎）
- **Status**: Complete（待 CK 於手機 Telegram 審核核准公開）
- **Done**:
  - **100% 一手查證 2026/12/14 OpenAI Skydive 發表會資料**：涵蓋 `GPT-6.1 Terra` 即時影音串流（17x 預設／26x Pro 500 最快檔）、`OSWorld 2.1`（人類 1.6 小時／舊版 11 分鐘 ➜ Skydive 2 分鐘、準確度不掉）、Steve Way ＆ Danny Kurtzman 肌肉萎縮症創作者獨立剪片真人案例、`Overlay` 螢幕畫箭頭教學、動滑鼠／連按兩下 Esc 秒接管，以及三盆冷水（安全檢查觸發時仍可能留存逐字稿與摘要送人工審核、首發限 macOS 26+ 無 Windows／Free／Plus、Pro 100／200／500 美元高月費與最快檔每週僅 2.7 小時）
  - **首支完整套用 Framework v2.0 ＋ 中段實拍紀實穿插**：
    - `Gate-0-Preflight` 開拍前 6 格 0 錯 0 警通過；全集 8 段《先震撼、後冷靜》架構（`heroOverlay` 前 3 秒 `快 26 倍！` 大字鉤子 → 3 連蒙太奇 → 真人案例 → 即時串流原理＋Pixabay 實拍穿插 `voice-desk.mp4` → `BenchmarkProofCard` 兩組硬數字 → 控制感清單＋Pixabay 實拍穿插 `mac-work.mp4` → `ColdWaterCard` 三盆冷水＋`warn` 吉祥物 → `ChannelOutro` 具體互動留言問題）
    - 生成 6 張原創無字視覺（3 張 POV B-Roll＋3 張 3D Pixar 封面／案例／原理圖）＋ 自動抓取 2 段 Pixabay 免費 1080p 實拍紀實短片；於視覺抽檢時抓出並清除 `S03`/`S04` 舊集預設浮動標籤，改掛 Skydive 專屬動態標籤
  - **Audio-First 配音與全閘門過關**：MLX `Qwen3-TTS` 鎖定 `anchor.wav` 一次零重試合成 8 幕旁白（`03:15`）；`Gate-0-Preflight`、`Gate-1A-Script`（930 字 0 錯 0 警）、`Gate-2-Audio`（8／8 幕 0 錯 0 長靜音）、`Gate-3A-Schema`（13／13 幕 0 錯）、`tsc --noEmit`、發布包解析（含 `## 📣 貼文文案` 與 FB 零外連檢核）及 7 張關鍵幀／最終成片抽幀視覺驗收全數通過
  - **正式產出（`-14.0 LUFS` 標準化＋`+faststart`）**：
    - 1080p 正片：`out/ep10-openai-skydive.mp4`（`48 MB`，`03:15`）
    - 9:16 雙語 Shorts：`out/ep10-openai-skydive-shorts.mp4`（`4.8 MB`，`56.7s`，`S01 + S05 + S08`）
    - 大廣告海報封面：`out/ep10-openai-skydive-thumbnail.png`（`1280×720`，`1.0 MB`）
    - YouTube SEO 上架包＋先震撼後冷靜社群貼文：`episodes/ep10-openai-skydive/YOUTUBE_PUBLISH_PACK.md`
  - **雲端送審**：已上傳 Google Drive 審片匣（`https://drive.google.com/file/d/1-4TUKAAJ0UMDhS9ZBDz9gSwtov9kGBDq/view?usp=drivesdk`）並推播封面與審核按鈕至 Telegram `@ck_video_review_bot`（`job_id=cecfc33454`）
- **Next**: 等待 CK 於手機 Telegram 預覽核准公開（核准後自動四平台連發，且 Threads 與 FB 將直接採用新版 `## 📣 貼文文案` 獨立成標格式）。
- **Blocker**: 無。

### [2026-12-16 09:12] — 升級影片生產框架 v2.0：《先震撼、後冷靜》8 段引擎＋開拍前 6 格 Gate-0＋發布包雙格式解析（EP10 起生效）
- **Phase**: Phase 9（影音工廠框架 v2.0 結構化升級，100% 向下相容 EP01～EP09）
- **Status**: Complete
- **Done**:
  - **新增／升級 Remotion 視覺元件**：
    - `src/components/BrollHookScene.tsx`：新增 `heroOverlay`（第 1 段前 3 秒超大電光黃 `[最大數字] + [一句結果]` 鉤子字卡＋`pop.mp3`）
    - 新增 `src/components/BenchmarkProofCard.tsx`（第 5 段數字驗證：左 3 階能力躍升＋來源標記、右真實任務時間對決＋生活比喻＋倍數印章）
    - 新增 `src/components/ColdWaterCard.tsx`（第 7 段三盆冷水：固定順序 `隱私風險 → 平台門檻 → 荷包成本`，逐卡輪播亮框＋`pop.mp3`，吉祥物自動預設切 `warn` 表情）
    - 升級 `src/components/ChannelOutro.tsx`（支援 `discussionPrompt` 具體留言問題黃底氣泡）、`src/EpisodeVideo.tsx`、`src/ShortsVideo.tsx`（60 秒精簡 Shorts 自動萃取 `benchmark-proof` 1 組數字與 `cold-water` 限制）
  - **新增確定性品管閘門與修復發布包解析**：
    - `scripts/qa-gates.py` 新增 `--gate preflight`（強制檢核開拍前 6 格 `preflight`，缺 `maxNumber` 或 `realCase` 直接攔截；自動檢查前 3 秒無自介＋有數字、正片講出限制與價格、結尾具體留言問題、100% 雙語字幕）並加入 `benchmark-proof`、`cold-water` 與 `clips`／`mascot` 資產檢核
    - 修復並升級 `scripts/publish/common.py`：同時支援舊版與新版（`## 🎯 主標題`、`## 📝 影片簡介`、`## 🏷️ 標籤`）Markdown 格式，並新增 `## 📣 貼文文案` 解析（自動套用「先震撼、後冷靜」貼文模板，FB 正文自動清零外連防限流）
  - **永久化標準模板、雙審查官 Rubric 與 Skill v2.0**：
    - 新建 `pipeline/templates/shock-then-calm-template.md` 與標準範例 `episodes/framework-v2-showcase/episode.json`
    - 升級 `pipeline/rubrics/mom-test-critic.md`、`pipeline/rubrics/visual-qa-critic.md` 與 `.agents/skills/ai-video-production/SKILL.md`
  - **驗證全部通過**：`tsc --noEmit`（1／1）、`py_compile`（2／2）、`scripts/publish/test_framework_v2.py`（5／5）、`--gate preflight`（1／1）、`--gate schema`（showcase + EP09 回歸 2／2）、4 張關鍵幀視覺抽檢（4／4，已修正右下角吉祥物安全留白至 0 重疊）
- **Next**: EP10 起自動套用「開拍前 6 格 Gate-0 → 8 段先震撼後冷靜腳本 → 紀實中段穿插 → 60 秒精簡 Shorts ＋ 獨立成標社群貼文」完整管線。
- **Blocker**: 無。

### [2026-12-15 22:36] — 升級「中段紀實短片穿插引擎（`CutawayOverlay`）」＋ Pexels／Pixabay 免費實拍自動抓取工具（EP10 起生效）
- **Phase**: Phase 9（紀實風格升級：消除唸簡報感，100% 向下相容 EP01～EP09）
- **Status**: Complete（待 CK 將免費 `PEXELS_API_KEY` 填入 `.env.local` 即可於 EP10 全自動抓片穿插）
- **Done**:
  - **新增 `CutawayOverlay.tsx` 與 `CutawayClip` 型別（`src/types.ts`、`src/EpisodeVideo.tsx`）**：任何場景可透過 `cutaways` 於中段自動切入全幅（`fullscreen`）或畫中畫（`pip`）寫實實拍 `.mp4`／寫實運鏡圖，自動疊於 `ExplainerLayout` 之上、`MascotOverlay` 與雙語 `SubtitleBar` 之下並附輕柔 `whoosh.mp3` 轉場與品牌徽章
  - **新增全自動無版權實拍抓取工具 `scripts/fetch-broll-clips.py`**：支援 Pexels（首選）與 Pixabay（備援）免費商用無版權實拍影片 API、單條與 `--manifest` 批次模式、強制路徑安全鎖在 `public/` 內，並自動以 FFmpeg 標準化為 `1920x1080` 30fps 靜音 H.264 `+faststart`；同步更新 `package.json`（`broll:check` / `broll:fetch`）、`.env.local.example`、`scripts/qa-gates.py`（Gate 3A 新增 `cutaways` 檢核）與永久 Skill `.agents/skills/ai-video-production/SKILL.md`（新增第 3B 節紀實穿插鐵律）
  - **驗證通過**：`tsc --noEmit`、`py_compile`、`scripts/test_fetch_broll_clips.py`、EP09 Gate 3A 回歸檢核全數通過
- **Next**: CK 至 `https://www.pexels.com/api/` 免費申請 API Key 貼入 `.env.local` 的 `PEXELS_API_KEY=`，明天 **EP10** 就會自動抓真實紀實短片穿插中段！
- **Blocker**: 無。

### [2026-12-15 22:03] — 完成 EP09（`ep09-ai-eye-recovery`）螢幕族視覺回血 3 招＋AI 30 秒免費護眼神器全套成片並送審（`job_id=76dfd5d2d8`）
- **Phase**: Phase 9（選項 B 爆款跨界試水溫：原創眼科實證護眼＋30 秒 AI 離線工具教學）
- **Status**: Complete（待 CK 於手機 Telegram 審核核准公開；明日新集從 EP10 接續）
- **Done**:
  - **爆款解析與合規原創改寫（`episodes/blueprints/ep09-ai-eye-recovery.md` ＋ `episodes/ep09-ai-eye-recovery/`）**：
    - 解析 B 站 383.5 萬播放爆款 `BV1HUyGzPEVU`，採選項 B 切角留在 `AI 條條通` 試水溫，並嚴守 YouTube 醫療健康（YMYL）安全紅線：不宣稱逆轉真性近視，引用 **Cochrane 2023（17 篇 RCT、619 人）** 濾藍光研究、**美國眼科學會（AAO）** 20-20-20 與眨眼數據、區分血管收縮劑反彈性充血 vs. 無防腐劑單支人工淚液、補齊 40–42°C 溫熱敷禁忌與 4 大紅旗症狀就醫紅線
    - 實際寫出可離線本機執行的單檔工具 `episodes/ep09-ai-eye-recovery/ai-eye-care-helper.html`（20-20-20 遠眺倒數／5 輪完整眨眼節拍器／睡前 10 分鐘熱敷倒數＋安全提醒），並以 Chrome headless 實拍 3 張零個資運作畫面（`public/episodes/ep09-ai-eye-recovery/real-ui/eye-helper-{far,blink,warm}.png`）
  - **零動舊集嚴格隔離＋向下相容元件升級**：
    - 獨立產出 3 張寫實無字 POV B-Roll（`broll-{late-screen,desk-myths,window-distant}.jpg`）＋2 張無字 3D Pixar 視覺圖（`thumbnail-hero.jpg`、`analogy-eye-fist.jpg`），沿用 4 表情吉祥物與 EP05 零個資繁中 ChatGPT 隱私設定實機圖
    - 升級 `src/types.ts` 與 `src/components/AnalogyStage.tsx` 新增選填 `floatingPills` / `hudBadge` / `badgeSuffix`（100% 向下相容 EP01～EP08，EP09 顯示護眼專屬氣泡與 HUD）
  - **Audio-First 配音＋全品質閘門通過**：
    - MLX `Qwen3-TTS` 鎖定 `anchor.wav` 一次零重試合成 9 幕旁白（`04:58`），全閘門通過：`tsc --noEmit`（跑了 1／共 1 通過）、Gate 1A（1,482 字 0 錯 0 警）、Gate 2（跑了 9／共 9 幕通過，0 錯 0 警 0 長靜音）、Gate 3A（跑了 14／共 14 幕 0 錯）、`missing_en == []`（雙語字幕 100% 覆蓋）、封面＋10 張關鍵幀（含 `s03-v2`/`s06-far-v2` 重檢）＋3 張正片與 2 張 Shorts 成片抽幀視覺驗收全數通過
  - **正式產出（`-14.0 LUFS` 響度標準化、48kHz AAC、`+faststart`）**：
    - 1080p 正片：`out/ep09-ai-eye-recovery.mp4`（`58.7 MB`，`04:58.10`）
    - 9:16 雙語 Shorts：`out/ep09-ai-eye-recovery-shorts.mp4`（`9.3 MB`，`54.50s`，`S01 + S03`）
    - 大廣告海報封面：`out/ep09-ai-eye-recovery-thumbnail.png`（`1280×720`）
    - YouTube SEO 上架包：`episodes/ep09-ai-eye-recovery/YOUTUBE_PUBLISH_PACK.md`
  - **雲端送審完成**：Google Drive 審片匣（`https://drive.google.com/file/d/13_PemXAIWBJRFyb174r9sCHB5r3p5XSR/view?usp=drivesdk`）＋ Telegram 審片卡（`job_id=76dfd5d2d8`）
- **Next**: 等待 CK 於手機 Telegram 預覽核准上架 EP09；明日新集從 **EP10** 接續。
- **Blocker**: 無。

### [2026-12-15 20:57] — 完成 EP08（`ep08-gpt63-astra`）GPT-6.3 Astra 全新視覺升級版全套成片並送審（A 類寫實快切＋B 類四表情圓形吉祥物＋C 類招式大字卡與鎖屏通知）
- **Phase**: Phase 9（EP08 新視覺引擎升級與 Telegram 選題端到端產片送審）
- **Status**: Complete（待 CK 於手機 Telegram 審核核准公開）
- **Done**:
  - **新視覺引擎元件（100% 向下相容、零動舊集 EP01～EP07）**：
    - 新增 `src/components/BrollHookScene.tsx`（A 類全幅寫實 POV 快切，支援 `.jpg` 運鏡與未來直接替換 Kling/Veo `.mp4`）
    - 新增 `src/components/MascotOverlay.tsx`（B 類圓形漫畫畫中畫吉祥物，零綠幕髒邊、避開雙語字幕與 YouTube 浮水印、講話黃圈律動，補齊 `public/mascot/mascot-{explain,surprise,think,warn}.jpg` 全套 4 表情永久複用）
    - 升級 `src/components/MicroBumper.tsx`（支援 C 類 1.6s 黑底白字自訂招式大標題）、`src/components/PhoneChatMockup.tsx`（新增 `variant: 'lockscreen'` 鎖屏通知彈出＋`ding.mp3`）、`src/ShortsVideo.tsx`（9:16 豎版自動支援 `broll-hook` 連續畫面切換）與 `scripts/qa-gates.py`（加入 `broll-hook`）
    - 先產出 27.1 秒風格測試片 `out/ep08-style-test.mp4` 經 CK 確認「就是這種風格」後啟動正式 EP08
  - **EP08 一手事實查證與原創產片（`episodes/ep08-gpt63-astra/`）**：
    - 查證 2026/12/11 剛發表之 OpenAI **GPT-6.3 Astra**（原生影音理解、24 小時持續模式、ChatGPT Plus/Pro/Business 額度升 3 倍＋提速 25%、個人版預設開啟訓練須關閉）並依原創規範全新改寫台灣大眾口語腳本
    - 獨立產出 3 張無字寫實 POV B-Roll＋2 張 3D Pixar 主視覺／比喻圖，並沿用 2026 繁中去個資 ChatGPT 實機設定截圖搭配動態移動紅框
    - MLX `Qwen3-TTS` 鎖定 `anchor.wav` 一次合成 10 幕旁白（`04:27`），全閘門過關：`tsc --noEmit`（1／1）、Gate 1A（1,302 字 0 錯 0 警）、Gate 2（10／10 幕 0 錯 0 警 0 長靜音）、Gate 3A（16／16 幕 0 錯）、`missing_en == []`、7 張關鍵幀與成片抽幀視覺驗收全數通過
  - **正式產出（`-14.0 LUFS` 響度標準化＋`+faststart`）**：
    - 1080p 正片：`out/ep08-gpt63-astra.mp4`（`51.1 MB`，`04:27`）
    - 9:16 雙語 Shorts：`out/ep08-gpt63-astra-shorts.mp4`（`4.2 MB`，`45.7s`，`S01 + S07`）
    - 大廣告海報封面：`out/ep08-gpt63-astra-thumbnail.png`（`1280×720`）
    - YouTube SEO 上架包：`episodes/ep08-gpt63-astra/YOUTUBE_PUBLISH_PACK.md`
  - **雲端送審**：已上傳 Google Drive 審片匣（`https://drive.google.com/file/d/1_AQQFLccX8vxUd9KeJeaoysi526D7-B-/view?usp=drivesdk`）並推送封面預覽與審核按鈕至 Telegram `@ck_video_review_bot`（`job_id=7c4e79e0e9`）
- **Next**: 等待 CK 於手機 Telegram 預覽核准上架（若日後將 B-Roll 底圖或吉祥物圖丟進 Kling 3.0 轉 5 秒 MP4，只需將檔名填入 `videoPath` / `mascot.assets` 即可無縫升級真實動態）。
- **Blocker**: 無。

### [2026-12-14 21:49] — Meta API 恢復後一鍵補發完成：EP04 / EP05 / EP06 / EP07 四集「四平台全線公開上線」（8／8 成功）
- **Phase**: Phase 9（Meta API 恢復補發與四平台全線同步）
- **Status**: Complete
- **Done**:
  - 新增可重複利用補發腳本 `scripts/publish/retry-failed-social.py`（自動驗證 Threads 與 FB 粉專 `--whoami`、只補發 `partial_failed` 之失敗平台、同步以鎖定寫入將 `.auth/pending-jobs.json` 更新為 `published`）
  - **四集補發全部一次通過（跑了 8／共 8 通過：4 Threads 9:16 短片＋自回連結 ＋ 4 Facebook 粉專 Reels＋首則留言）**：
    - **EP04（AI 幫孩子學習）**：YT `https://youtu.be/mOnX0JsNFkM` ｜Threads `17950047774380809`（自回 `18121358896816069`）｜FB Reels `122100175923582263`（首則留言 `1324918913123079_1827281325200048`）
    - **EP05（ChatGPT 資安）**：YT `https://youtu.be/ZHHDmyozQFk` ｜Threads `18122095940090094`（自回 `18353290375281646`）｜FB Reels `122100177321582263`（首則留言 `1078791608582406_1681188396846382`）
    - **EP06（Gemini 資安）**：YT `https://youtu.be/I2FnAjiZmZw` ｜Threads `18126616016472197`（自回 `17920316940474178`）｜FB Reels `122100178611582263`（首則留言 `2649628328888921_1526010479403980`）
    - **EP07（Claude 資安）**：YT `https://youtu.be/TmXRYUqyhGQ` ｜Threads `17983947636175997`（自回 `18041488127895226`）｜FB Reels `122100180039582263`（首則留言 `1485925259563160_2282996539258101`）
- **Next**: 今日 EP04～EP07 四集已全數於 YouTube、YouTube Shorts、Threads、Facebook 粉專四平台完整上架；後續可依需要將 EP05～EP07 與補發腳本開 PR 推上 GitHub。
- **Blocker**: 無。

### [2026-12-14 16:22] — 完成 EP07（`ep07-claude-privacy`）Claude 5 大隱私與防盜刷實機教學全套成片並送審（`8afd823c46`）——三大 AI 資安三部曲全部收官！
- **Phase**: Phase 9（前三大 AI 資安三部曲 #3 壓軸：EP07 Claude 端到端產片與送審）
- **Status**: Complete（EP05 / EP06 / EP07 三部曲全數送審待 CK 於 Telegram 核准公開）
- **Done**:
  - **零動舊集嚴格隔離**：全程未修改 `ep01`～`ep06`，獨立建置 `episodes/ep07-claude-privacy/`、`public/episodes/ep07-claude-privacy/` 與 `src/Root.tsx`（`EP07-ClaudePrivacy-{Full,Shorts,Thumbnail}`）
  - **Chrome DevTools 實機 0 個資繁中截圖（4 張）＋ 3 張 3D Pixar 配圖**：透過獨立偵錯 Chrome（`127.0.0.1:9222`）與 `scripts/capture-claude-ep07.mjs` 實拍 2026 繁中 `設定 ➜ 隱私權（協助改善我們的 AI 模型／位置中繼資料／已分享對話與成品／已上傳檔案）`、`新增對話（右上角鬼魂無痕圖示）`、`您的外掛程式（連接器／Skills／Google Drive）`、`設定 ➜ 帳單（帳單明細與側欄全面模糊）`，經 FFmpeg 精準去識別化並人工視覺確認 **0 個資外洩**；另生成 3 張無字 3D Pixar 插畫
  - **Audio-First 配音＋全閘門過關**：鎖定 `anchor.wav` 一次零重試合成 12 幕旁白（`05:44`），Gate 1A（1,765 單位 0 錯 0 警）／Gate 2（12／12 幕 0 錯 0 靜音）／Gate 3A／`missing_en == []`／`tsc --noEmit`／7 張關鍵幀視覺抽檢（並順手清除 S07 字幕 `.env` 反引號）＋成品音軌實聽全數通過
  - **正式產出（`-14.0 LUFS` 響度標準化＋片頭 0–6.8s 強化＋`+faststart`）**：
    - 1080p 長片：`out/ep07-claude-privacy.mp4`（`59 MB`，`05:44`，`-14.0 LUFS`，`LRA 1.9 LU`）
    - 9:16 雙語 Shorts：`out/ep07-claude-privacy-shorts.mp4`（`3.6 MB`，`56.9s`，`-14.2 LUFS`，`LRA 1.6 LU`，`S01 + S11`）
    - 大廣告海報封面：`out/ep07-claude-privacy-thumbnail.png`（`1280×720`，`953 KB`）
    - YouTube SEO 上架包：`episodes/ep07-claude-privacy/YOUTUBE_PUBLISH_PACK.md`
  - **送審完成**：Google Drive（`https://drive.google.com/file/d/1t42Pav7njr9I93K7jcA_sZpefa1jmQQA/view?usp=drivesdk`）＋ Telegram 審片卡（`job_id=8afd823c46`）
- **Next**: 等待 CK 於手機 Telegram 審核 EP05 / EP06 / EP07 並點擊核准上架（若之後要修復 Threads / Facebook 粉專自動同步，完成 Meta 帳號驗證後再重試即可）。
- **Blocker**: 無。

### [2026-12-14 13:20] — 完成 EP06（`ep06-gemini-privacy`）Google Gemini 6 大隱私與防盜刷實機教學全套成片並送審（`5e8a2d82ff`）
- **Phase**: Phase 9（前三大 AI 資安三部曲 #2：EP06 Google Gemini 端到端產片與送審）
- **Status**: Complete（待 CK 於 Telegram 核准公開；接下來待核准並登入 Claude 後進行壓軸 EP07 Claude）
- **Done**:
  - **零動舊集嚴格隔離**：全程未修改 `ep01`～`ep05`，獨立建置 `episodes/ep06-gemini-privacy/`、`public/episodes/ep06-gemini-privacy/` 與 `src/Root.tsx`（`EP06-GeminiPrivacy-{Full,Shorts,Thumbnail}`）
  - **Chrome DevTools 實機 0 個資繁中截圖（5 張）＋ 3 張 3D Pixar 配圖**：透過獨立偵錯 Chrome（`127.0.0.1:9222`）與 `scripts/capture-gemini-ep06*.mjs` 實拍 2026 繁中 `Gemini 應用程式活動（對話文字與附件／音訊 Live 分開開關＋18 個月自動刪除＋管理我的活動驗證模式）`、`Gemini 連結應用程式（Workspace／YouTube／聯絡人）`、`官方隱私權中心`、`Google 帳戶安全性（2FA＋密碼金鑰）`、`第三方應用程式與服務（個人連動清單 y>56% 完整 boxblur 遮蔽）`，人工視覺確認 **0 個資外洩**；另生成 3 張無字 3D Pixar 插畫
  - **Audio-First 配音＋全閘門過關**：鎖定 `anchor.wav` 一次零重試合成 12 幕旁白（`05:56`），Gate 1A（1,852 單位 0 錯 0 警）／Gate 2（12／12 幕 0 錯 0 靜音）／Gate 3A／`missing_en == []`／`tsc --noEmit`／7 張關鍵幀視覺抽檢＋成品音軌實聽全數通過
  - **正式產出（`-14.0 LUFS` 響度標準化＋片頭 0–6.8s 強化＋`+faststart`）**：
    - 1080p 長片：`out/ep06-gemini-privacy.mp4`（`61 MB`，`05:56`，`-14.0 LUFS`，`LRA 1.9 LU`）
    - 9:16 雙語 Shorts：`out/ep06-gemini-privacy-shorts.mp4`（`3.6 MB`，`57.8s`，`-14.0 LUFS`，`LRA 1.5 LU`，`S01 + S11`）
    - 大廣告海報封面：`out/ep06-gemini-privacy-thumbnail.png`（`1280×720`，`993 KB`）
    - YouTube SEO 上架包：`episodes/ep06-gemini-privacy/YOUTUBE_PUBLISH_PACK.md`
  - **送審完成**：Google Drive（`https://drive.google.com/file/d/1CwCH3VVkOi6KTDt5FQ5fYASqLKvhRK_n/view?usp=drivesdk`）＋ Telegram 審片卡（`job_id=5e8a2d82ff`）
- **Next**: 等待 CK 審片核准 EP06；確認開始壓軸 **EP07（Claude 5 大隱私與防盜刷設定）** 並於專用 Chrome 分頁登入 `https://claude.ai` 後立刻開工。
- **Blocker**: 無。

### [2026-12-14 12:42] — 完成 EP05（`ep05-chatgpt-privacy`）ChatGPT 6 大隱私與防盜刷實機教學全套成片並送審（`c81d7ce4a0`）
- **Phase**: Phase 9（前三大 AI 資安三部曲 #1：EP05 ChatGPT 端到端產片與送審）
- **Status**: Complete（待 CK 於 Telegram 核准公開；接下來依核准逐片做 EP06 Gemini → EP07 Claude）
- **Done**:
  - **零動舊集嚴格隔離**：全程未修改 `ep01`～`ep04`，獨立建置 `episodes/ep05-chatgpt-privacy/`、`public/episodes/ep05-chatgpt-privacy/` 與 `src/Root.tsx`（`EP05-ChatGPTPrivacy-{Full,Shorts,Thumbnail}`）
  - **Chrome DevTools 實機 0 個資繁中截圖（5 張）＋ 3 張 3D Pixar 配圖**：透過獨立偵錯 Chrome（`127.0.0.1:9222`）與 `scripts/capture-chatgpt-ep05*.mjs` 實拍 2026 繁中 `資料控制`、`個人化與記憶`、`已共享的連結（全連結標題高斯模糊）`、`安全性與登入 (MFA)`、`暫存對話（左側欄完全隱藏）`，人工視覺確認 **0 個資外洩**；另生成 3 張無字 3D Pixar 插畫
  - **Audio-First 配音＋全閘門過關**：鎖定 `anchor.wav` 一次零重試合成 12 幕旁白（`06:24`），Gate 1A（2,015 字 0 錯 0 警）／Gate 2（12／12 幕 0 錯 0 靜音）／Gate 3A／`missing_en == []`／`tsc --noEmit`／7 張關鍵幀視覺抽檢（含封面寬度微調與 `AccentKey` 對齊）＋成品音軌實聽全數通過
  - **正式產出（`-14 LUFS` 響度標準化＋片頭強化＋`+faststart`）**：
    - 1080p 長片：`out/ep05-chatgpt-privacy.mp4`（`69 MB`，`06:24`，`-13.9 LUFS`）
    - 9:16 雙語 Shorts：`out/ep05-chatgpt-privacy-shorts.mp4`（`6.8 MB`，`59.2s`，`-14.3 LUFS`，`S01 + S05`）
    - 大廣告海報封面：`out/ep05-chatgpt-privacy-thumbnail.png`（`1280×720`，`1.0 MB`）
    - YouTube SEO 上架包：`episodes/ep05-chatgpt-privacy/YOUTUBE_PUBLISH_PACK.md`
  - **送審完成**：Google Drive（`https://drive.google.com/file/d/1-l0zUm6WWwfRYXukKQb6gA72c3oEbAyK/view?usp=drivesdk`）＋ Telegram 審片卡（`job_id=c81d7ce4a0`）
- **Next**: 等待 CK 審片核准 EP05；確認開始 EP06（Google Gemini 隱私與防盜刷，專用 Chrome 分頁已登入 Gemini！）後立刻接著拍齊截圖製作 EP06。
- **Blocker**: 無。

### [2026-12-14 10:50] — EP04 音量拉升至 -14 LUFS＋移除雙語音軌字樣重送審（`f3b1df1ebf`），並完成 EP05/06/07 三部曲獨立藍圖規劃
- **Phase**: Phase 9（EP04 修復重送審＋EP05/06/07 資安三部曲規劃）
- **Status**: Complete（待 CK 於 Telegram 核准 EP04，並確認 EP05/06/07 規劃與實機截圖方式）
- **Done**:
  - **EP04 音訊診斷與修復重出**：停止背景舊修復 PID `35487`；確認原檔 13/13 幕皆有人聲但響度偏低（`-17.9 LUFS`、前 7 秒片頭僅 `-29 dB`）；依 CK 指示先放棄雙語音軌，清乾淨 `episodes/ep04-ai-kids-study-plan-a/episode.json`、`YOUTUBE_PUBLISH_PACK.md` 與 `src/Root.tsx` 全部「音軌」字樣改為「中英雙語字幕」
  - **通過品管並重出標準化音量成片**：`tsc --noEmit`、Gate 1A / 2（11/11 幕）/ 3A 全數通過；重出封面（視覺抽檢通過）、1080p 正片（`out/ep04-ai-kids-study.mp4`，`56 MB`，`05:04`，標準化 **`-14.0 LUFS`**、前 7 秒拉升至 `-16.8 dB`、`+faststart`）與 9:16 Shorts（`out/ep04-ai-kids-study-shorts.mp4`，`13 MB`，`59.4s`，`-14.2 LUFS`）
  - **重新送審並結案退件工單**：上傳 Google Drive（`https://drive.google.com/file/d/1UTMY8zwoeUcBw39ovMvAYZE1Lb-JSQVe/view?usp=drivesdk`）並推播最新 Telegram 審片卡（`job_id=f3b1df1ebf`）；已將退件工單 `42f050b8ec` 標記 `resolved`
  - **完成前三大 AI 資安三部曲獨立藍圖（待核准）**：`episodes/blueprints/ep05-chatgpt-privacy-security.md`、`ep06-gemini-privacy-security.md`、`ep07-claude-privacy-security.md`
- **Next**: 等待 CK 審核 EP04 並點核准上架；確認 EP05/06/07 規劃與 ChatGPT 6 張實機設定截圖取得方式後，逐片從 EP05 開工。
- **Blocker**: 無。

### [2026-12-13 21:33] — EP04《用 AI 提升孩子學習效率（方案 A）》企劃藍圖定案並加入每日 5 大話題置頂佇列
- **Phase**: Phase 9（自訂企劃置頂選題與藍圖串接）
- **Status**: Complete
- **Done**:
  - **寫入完整 EP04 方案 A 企劃藍圖**：新建 `episodes/blueprints/ai-kids-study-plan-a.md`（國小高年級～國中家長實機教學、華頓 -17%／MIT 83% 科學鉤子、14 幕分鏡、NotebookLM ＋ Gemini 引導式學習 ＋ ChatGPT 學習模式 ＋ AI 費曼／錯題本融入 StudyStack 2 條防流暢性錯覺心法「首斷步＋5 弱項上限＆當天寫對最高 2/5、隔天零提示才過關」、3 組家長照抄指令、兒童隱私 3 紅線、片尾 StudyStack 互動彩蛋、9:16 Shorts 切角，以及**中英雙語音軌 MLA 獨立英文配音混音軌＋100% 中英雙語字幕＋中英標題／封面／角標顯著標註**規格）
  - **新增自訂置頂選題＋藍圖自動載入機制**：
    - `scripts/publish/topic_prefs.py` 新增 `.auth/pinned-topics.json` 管理（`load_pinned_topics`、`add_pinned_topic`、`mark_pinned_topic_status`），並在選題（`pick`）或退掉（`down`）時自動解除置頂避免後續重複
    - `scripts/publish/daily-ai-topics.py` 在每日 Top-5（非 `/search`、`/want`）自動將啟用中的置頂企劃排入第 `1️⃣` 位（補齊其餘 4 則熱門 AI 話題、保留自訂切角並以 `📌` 標示）
    - `scripts/publish/telegram-approval-bot.py` 新增 `load_topic_blueprint_md()`（嚴格限制於 `episodes/` 內防路徑穿越），點選「選這題」時自動將藍圖全文寫入 `episodes/NEXT_TOPIC_BRIEF.md` 並引導產片 Agent 直接照藍圖執行
  - **已寫入明日置頂選題並通過測試**：`.auth/pinned-topics.json` 已加入 `ep04-ai-kids-study-plan-a`（同時附 `suggestions` 指向藍圖檔作雙重保險）；`py_compile` 通過，`scripts/publish/test_pinned_topics.py` 跑了 4／共 4 通過
- **Next**: 明天 09:00 Telegram 推播 5 大話題時，第 `1️⃣` 題即是本企劃；直接點 `1️⃣ 選這題` 即可照藍圖自動開工製作 EP04（若想讓背景 Bot 同步啟用「自動內嵌完整藍圖＋選後自動取消置頂」，可於終端機重啟一次背景 Bot）。
- **Blocker**: 無。

### [2026-12-13 19:52] — EP03 核准上架（YT＋Shorts＋Threads 通關）＋修復 Facebook 永不過期粉專權杖與熱重載
- **Phase**: Phase 9（Facebook 粉專永久權杖自動化與 EP03 補發）
- **Status**: Complete
- **Done**:
  - **升級 `scripts/publish/post-facebook.py` 與 `package.json`**：
    - 新增 `npm run auth:facebook`（`--make-permanent`），支援自動辨識「60 天長效用戶權杖」或「延長後粉專權杖」，自動換取永不過期粉專權杖並以 `0600` 原子寫入 `.env.local`（絕不印出明文）
    - 新增 `load_fresh_env_local()`，背景 Telegram 機器人重試時會直接從磁碟重讀最新 `.env.local`，輪換 Token 後無需重啟背景機器人即可生效
  - **完成綁定並驗證**：已成功鎖定並寫入 Facebook 粉專 **`AI 條條通`（ID: `1553797554474948`）** 之長效／永不過期粉專權杖
  - **EP03 四平台全數上線**：
    - YouTube 正片：`https://youtu.be/e4SN9D0xDQE`
    - YouTube Shorts：`https://youtube.com/shorts/ayuzf8SDF9M`
    - Threads 9:16 短片＋自回連結：`Post ID 18143684557643168` / `Reply ID 18136382851824715`
    - Facebook 粉專 Reels：`Post ID 122099151711582263` / `Video ID 2142097839754007`
  - **修復 FB Reels 自動首則留言 `#12` 報錯並實測上線**：Meta Graph API v25 不接受裸 `post_id` 留言（會誤判成廢棄的 singular Status API）；已升級 `post-facebook.py` 新增 `build_comment_candidates()`（優先打 `/{video_id}/comments`，備援 `/{page_id}_{post_id}/comments`）與 `--comment-only` 補留言指令（單元測試跑了 2／共 2 通過），並實測成功於 EP03 FB Reels 留下首則 YouTube 導流留言（`first_comment_id: 2142097839754007_4519074635069475`）
- **Next**: 明天早上 09:00 Telegram 會自動推播新的 5 大熱門 AI 話題，一鍵點選即可開啟 EP04 全自動產片與四平台零手動發布！
- **Blocker**: 無。

### [2026-12-13 18:50] — 完成今日新集 EP03（`ep03-gemini-agent`）完整長片＋9:16 雙語短影音＋大廣告海報封面＋送審上線
- **Phase**: Phase 9（EP03 端到端全規格產片與送審）
- **Status**: Complete（待 CK 於 Telegram 核准公開）
- **Done**:
  - **修復 `scripts/publish/agent_engine.py` 背景偵測**：補齊 NVM Node/Claude 路徑自動掃描（`_nvm_node_bins()`），確保背景排程正確偵測本機 Claude Code 與 Antigravity 雙引擎
  - **零動舊集嚴格隔離**：全程完全未更動 `ep01-php2shell`、`ep02-meta-muse`、`ep02-meta-muse-10min`
  - **2026/12 最新事實查證＋全套自製與實拍視覺資產 (`public/episodes/ep03-gemini-agent/`)**：
    - 4 張 3D Pixar 風格配圖（`thumbnail-hero.jpg`、`hero-hook.jpg`、`analogy-three-ai.jpg`、`privacy-vault.jpg`）
    - 5 張零個資 Google 繁中官方實拍畫面（`real-ui/gemini-home-zh.png`、`workspace-ai-zh.png`、`gemini-privacy-zh.png`、`gemini-activity-guide-zh.png`、`gemini-workspace-ext-zh.png`）
  - **全規格雙語腳本與鎖定聲線配音**：
    - `episodes/ep03-gemini-agent/episode.json`（15 幕：`S00-COVER` 2.5s 大海報動態開場＋`S00` 4.5s M2 Logo 片頭＋`S01`–`S12` 實拍動框教學／三資料夾動畫／防誤寄與防盜刷 4 紅線＋`S13` 4 鍵動態片尾，100% 中英雙語對照字幕）
    - MLX `Qwen3-TTS-12Hz-1.7B-Base-8bit` 鎖定 `anchor.wav` 合成 13 幕音檔，Gate 1A（腳本）／Gate 2（音訊 13/13 幕通過）／Gate 3A（Schema）／`tsc --noEmit`／8 張關鍵幀視覺抽檢全數通過
    - 優化 `src/ShortsVideo.tsx` `extractBulletLines` 支援 `tutorial-step` 的 `steps` 陣列，並將 `EP03_SHORT_SCENES` 精準鎖定為 `['S01', 'S07']`（`59.12s < 60s`）
  - **正式產出檔案（`ffprobe` 驗證通過）**：
    - 完整長片：`out/ep03-gemini-agent.mp4`（`1920x1080`，`06:12` / `372.01s`，`81.5 MB`）
    - 9:16 雙語短影音：`out/ep03-gemini-agent-shorts.mp4`（`1080x1920`，`59.12s`，`13.9 MB`）
    - M2 Logo 大廣告海報封面：`out/ep03-gemini-agent-thumbnail.png`（`1280x720`，`948 KB`）
    - YouTube SEO 上架包：`episodes/ep03-gemini-agent/YOUTUBE_PUBLISH_PACK.md`
  - **送審完成（未自動公開）**：
    - Google Drive 審片匣：`https://drive.google.com/file/d/1Sp6rEFWmg1UmcYaBxtqr7hyDu1T5oQ0F/view?usp=drivesdk`
    - Telegram 審核卡片已推播：`job_id=5cb349833b`
- **Next**: 等待 CK 於手機 Telegram 預覽核准（核准前若尚未重啟最新四管齊下背景機器人，建議先跑一次 `bash scripts/publish/install-bot-autostart.sh`）。
- **Blocker**: 無。

### [2026-12-12 21:48] — 升級「四管齊下」自動分發：新增 YouTube Shorts 自動上架 ＋ Threads 9:16 短影片＋自回連結
- **Phase**: Phase 9（短影片多平台自動分發擴充）
- **Status**: Complete
- **Done**:
  - **YouTube Shorts 自動上傳（`scripts/publish/upload-youtube.py --shorts`）**：自動上傳 9:16 雙語 `*-shorts.mp4` 成 YouTube Shorts（`#Shorts`），並於簡介第 1 行直接置頂完整長片連結站內導流
  - **Threads 9:16 短影片＋防限流自回連結（`scripts/publish/post-threads.py`）**：免付費 CDN 方案——自動暫存 `*-shorts.mp4` 至 Google Drive 轉直連 HTTPS → 透過 Threads Graph API `media_type=VIDEO` 上傳短影片（正文 0 外連）→ 輪詢 `FINISHED` 發布後秒刪 Drive 暫存檔 → 自動發第 2 則自回（`reply_to_id`）附上 YouTube 完整連結（若暫存失敗自動優雅退回文字版）
  - **四管齊下整合進 Telegram 核准按鈕（`scripts/publish/telegram-approval-bot.py`）**：按「✅ 核准公開」一次完成 **1) YouTube 正片 → 2) YouTube Shorts → 3) Threads 9:16 短影片＋自回連結 → 4) Facebook 粉專 Reels＋延遲 45 秒首則留言連結**
  - **重出 M2 Logo 版 EP02 Shorts**：重新渲染 `out/ep02-meta-muse-shorts.mp4`（7.4 MB，嵌入官方 M2 ∞⚡ Logo），同步更新 `package.json` 與永久 Skill `.agents/skills/ai-video-production/SKILL.md`
  - **實測全線通關（EP02 9:16 雙語短片）**：
    - YouTube Shorts 公開上線：`https://youtube.com/shorts/aAeIyBWLJO0`（`#Shorts`＋簡介置頂長片連結＋`contains_synthetic_media: true`）
    - Threads 9:16 短影片公開上線：`Post ID 17889597645628243`（`@goodday.02270909`，零費用 Drive 暫存發布後已秒刪）＋防限流第 1 則自回連結上線（`Reply ID 17883373257633478`），並已將 8s＋重試延遲永久寫入 `post-threads.py`
- **Next**: 建好 FB 粉專＋重啟背景機器人即可一鍵核准 EP01 四管齊下全發！
- **Blocker**: 無。

### [2026-12-12 21:39] — 全元件嵌入定案 M2 莫比烏斯 × 閃電 Logo ＋ Telegram 審片卡升級三平台連發（YT + Threads + FB 粉專）
- **Phase**: Phase 9（品牌 Logo 全面落地與三平台審片卡更新）
- **Status**: Complete
- **Done**:
  - **專屬 M2 Logo (`public/branding/logo-transparent-1024x1024.png`) 全元件嵌入**：`ThumbnailCanvas.tsx`（封面左上角金邊招牌）、`ChannelIntro.tsx`（片頭 196px 發光主角）、`ExplainerLayout.tsx`（正片每幕左上角）、`ChannelOutro.tsx`（4 鍵動態片尾）、`ShortsVideo.tsx`（9:16 短片）
  - **Telegram 審片卡全面升級**：`scripts/publish/telegram-approval-bot.py` 卡片文案與按鈕更新為三平台連發（`1) YouTube + 2) Threads + 3) Facebook 粉專 Reels＋延遲 45 秒首則留言連結`）
  - **同步更新與重送審**：EP02 含 Logo 新封面已更新至線上 YouTube (`https://youtu.be/fIqwgBrZFFI`) 並傳圖至 Telegram；EP01 含 Logo 正片＋Shorts＋封面全數重出、清理舊 Drive 檔並重新推播最新三平台審片卡（`job_id=046e5c45e9`）
- **Next**: 請使用者 1) 建好「AI 條條通」FB 粉專並重刷 Token 貼入 `.env.local`；2) 在終端機重跑一次 `bash scripts/publish/install-bot-autostart.sh` 載入最新三平台機器人；3) 在 Telegram 點核准一鍵三平台連發！
- **Blocker**: 無。

### [2026-12-12 21:32] — 定案並輸出「AI 條條通 (@ai條條通)」M2 莫比烏斯環 × 閃電官方品牌套組（`public/branding/`）
- **Phase**: Phase 9（`09-04` 頻道官方品牌識別視覺套組）
- **Status**: Complete
- **Done**:
  - 設計多款 Logo（神龍、無限環、科技貓頭鷹、靈狐、圓形與橫向莫比烏斯環），最終依使用者定案 **M2（橫向 180° 翻轉立體莫比烏斯光帶 × 電光金閃電）** 搭配純淨極簡橫幅風格
  - 輸出全套可直接上傳 YouTube Studio 之正式品牌資產至 `07-Personal/ai-video-studio/public/branding/`：
    - `youtube-avatar-800x800.png`（800×800 頻道大頭貼）
    - `youtube-banner-2560x1440.png`（2560×1440 極簡橫幅封面，鎖定中央 `1546×423` 手機安全區）
    - `youtube-watermark-150x150.png`（150×150 影片右下角透明訂閱浮水印）
    - `logo-transparent-1024x1024.png`（1024×1024 高解析透明底 Logo，供 Remotion 片頭／封面複用）
- **Next**: 於 YouTube Studio「自訂 → 品牌宣傳」直接上傳三件套（大頭貼／橫幅／浮水印）；後續若有需要可將 `logo-transparent-1024x1024.png` 整合進 `ChannelIntro.tsx` 與 `ThumbnailCanvas.tsx`。
- **Blocker**: 無。

### [2026-12-12 21:00] — 新增 Facebook 粉專防限流自動導流（Reels/大封面＋延遲首則留言）與台灣公開社團引流包
- **Phase**: Phase 9（多平台自動導流擴充：YouTube ＋ Threads ＋ Facebook 粉專）
- **Status**: Complete
- **Done**:
  - 新建 `scripts/publish/post-facebook.py`（支援官方 Meta Graph API v21.0：`--whoami` 驗粉專、`--mode auto|reel|photo` 自動上傳 9:16 雙語 Reels 或大廣告海報封面圖、正文 0 外部連結、延遲 45 秒自動於第一則留言附 YouTube 網址防降觸及）
  - 串接入 `scripts/publish/telegram-approval-bot.py`（Telegram 點「✅ 核准公開」自動三平台連發：YouTube ＋ Threads ＋ Facebook 粉專）與 `package.json`（`whoami:facebook`、`publish:facebook:ep01`、`publish:facebook:ep02`）
  - 更新 `scripts/publish/common.py`（自動解析 `shorts_path` 與無網址 `facebook_caption`）、`.env.local.example` 與永久 Skill `.agents/skills/ai-video-production/SKILL.md`
  - 建立 `scripts/publish/FACEBOOK_GROWTH_KIT.md`（沿用「AI 條條通」Meta App 5 分鐘取粉專 Token 指南＋台灣活躍 AI／WordPress／資安公開社團直達搜尋清單＋EP01/EP02 高過審純乾貨貼文範本）
- **Next**: 請使用者於 `.env.local` 填入 `FACEBOOK_PAGE_ID` 與 `FACEBOOK_PAGE_ACCESS_TOKEN`，即可立刻執行 `npm run publish:facebook:ep02` 測試首發！
- **Blocker**: 無。

### [2026-12-12 20:15] — 雙集全面升級「大廣告海報風」(`ad-poster`) 封面＋影片 `00:00` 2.5 秒動態大封面開場＋Telegram 自動附封面預覽圖
- **Phase**: Phase 9（封面與開場廣告視覺大幅升級）
- **Status**: Complete
- **Done**:
  - **大廣告海報風封面 (`ThumbnailCanvas.tsx`, `variant: 'ad-poster'`)**：放射狀亮藍金光海報底＋鮮明大主視覺＋頂部金底 **`⚡ AI 條條通`** 招牌＋右上斜貼紅黃促銷貼紙（`免費AI必看!`／`CVSS 9.2 急!`）＋微傾斜超大兩行主標（`152px–178px` 亮藍大數字＋電光黃粗黑描邊＋`108px` 紅底黃框大廣告橫幅）＋底部 `fit-content` 副標條
  - **影片 `00:00` 2.5 秒動態大封面開場 (`CoverBillboardScene.tsx`)**：第 0 幀即顯示全幅大廣告海報封面（讓 Google Drive 與影片預覽第一眼就看到大封面），帶微縮放、流光掃過與漫畫貼紙脈動動畫，已加入 EP01 與 EP02 `episode.json` 並重出 `out/ep01-php2shell.mp4`（`29.4 MB`）
  - **Telegram 送審自動附封面預覽圖 (`tg_send_photo`)**：升級 `scripts/publish/telegram-approval-bot.py`，送審時先直接傳送真實封面圖至手機，再送審片按鈕卡片；並同步更新永久 Skill `.agents/skills/ai-video-production/SKILL.md`
  - **雙集即時更新上線**：EP02 線上 YouTube（`https://youtu.be/fIqwgBrZFFI`）已套用新版大廣告海報封面並傳圖至 Telegram；EP01 已替換 Google Drive 舊審片檔並重新推送附封面圖之審片卡片
- **Next**: 請使用者於手機 Telegram 檢視 EP02 新封面與 EP01 附圖審片卡，確認滿意即可一鍵公開上架 EP01。
- **Blocker**: 無。

### [2026-12-12 20:02] — EP01 (`ep01-php2shell`) 全面對齊「AI 條條通」最新製作原則＋超大字標題介紹封面＋送審完成
- **Phase**: Phase 9（EP01 規格全面升級與送審）
- **Status**: Complete
- **Done**:
  - **品牌與結構升級**：更新 `episodes/ep01-php2shell/episode.json` 為 `AI 條條通`、補齊 `00:00` 固定片頭（`S00` `channel-intro` 4.5s）與 4 鍵動態片尾（`S13` `channel-outro` 12.87s，導流至 EP02 隱私教學）、掛載 BGM 自動閃避與轉場音效 `sfx/whoosh.mp3`
  - **100% 中英雙語對照字幕**：全片 14 幕所有台詞補齊自然英文對照（`missing_en: []`）並對齊黃色重點亮標；用鎖定 `anchor.wav` 聲線補錄 `S12` 與 `S13`
  - **超大字標題介紹型封面 (`title-card`)＋9:16 雙語 Shorts＋YouTube SEO 上架包**：
    - 渲染 `out/ep01-php2shell-thumbnail.png`（`3 招看懂並修補` / `PHP2Shell 漏洞` / `CVSS 9.2・免登入接管 70% 網站`＋3D 爆單逃跑廚師）
    - 新增 `EP01-PHP2Shell-Shorts` 9:16 雙語短片（`out/ep01-php2shell-shorts.mp4`，`42.7s`）與完整 `episodes/ep01-php2shell/YOUTUBE_PUBLISH_PACK.md`（章節時間軸＋15 雙語 SEO 標籤＋置頂 3 行指令）
  - **品管全過**：Gate 1A / Gate 2 / Gate 3A / `tsc --noEmit` / 關鍵幀視覺抽檢全數通過，正式渲染 `out/ep01-php2shell.mp4`（`02:59`）並送審 Google Drive ＋ Telegram
- **Next**: 等待使用者於 Telegram 預覽核准後自動公開上架至 `AI 條條通`＋Threads 導流（上架後自動清空間）。
- **Blocker**: 無。

### [2026-12-12 19:48] — 封面全面升級為「大字標題介紹版」(`title-card`) 並同步更新至線上 YouTube 影片
- **Phase**: Phase 9（封面視覺優化與 Skill 標準沉澱）
- **Status**: Complete
- **Done**:
  - 升級 `src/components/ThumbnailCanvas.tsx` 新增 `variant: 'title-card'` 超大字標題介紹封面模板（主標題放大至 `122px–128px` 粗黑描邊＋亮藍大數字 `5`＋`52px` 紅底白框重點條＋底部 3 個 `34px` 亮點標籤＋右下角 YouTube 片長安全留白＋右側羽化無縫融合隱私護盾紅開關 3D 圖）
  - 重新渲染 `out/ep02-meta-muse-thumbnail.png` 並經視覺抽檢零接縫、手機小圖秒讀
  - 同步將大字標題介紹型封面規範寫入工作區永久 Skill `.agents/skills/ai-video-production/SKILL.md`
- **Next**: 套用更新至線上 YouTube 影片 `https://youtu.be/fIqwgBrZFFI`。
- **Blocker**: 無。

### [2026-12-12 18:55] — Windows 一鍵安裝環境 (`.bat`)＋一鍵建置開機流程 (`.bat`)＋全專案指令跨平台化完成
- **Phase**: Phase 9（Windows 完整一鍵落地與跨平台指令統一）
- **Status**: Complete
- **Done**:
  - **跨平台通用指令執行器 `scripts/run.mjs` ＋ `package.json` 全面改寫**：
    - 將 `package.json` 內全部 15+ 個 `.venv/bin/python`、`.venv-mlx/bin/python` 與 `bash` 指令全面改寫為 `node scripts/run.mjs ...`，100% 適用 Windows PowerShell/CMD 與 macOS！
    - 新增 `npm run tts:auto`（Windows 自動走免費免顯卡 `edge-tts` `zh-TW-YunJheNeural`，macOS 自動走 MLX `voice_clone`）、`npm run win:setup`、`npm run win:deploy`、`npm run win:bot:{start,stop,status,logs,uninstall}`、`npm run auth:drive`、`npm run whoami:{youtube,threads}`
  - **Windows 一鍵雙擊套件（`scripts/windows/`，全面處理 UTF-8 BOM / CRLF 與 `pythonw.exe` 無視窗 Log）**：
    - `1-安裝環境.bat` ＋ 升級版 `setup-windows.ps1`（`winget` 一鍵安裝 Git / Node.js LTS / Python 3.11 / FFmpeg / Chrome / Cloudflared，即時刷新 Session PATH、建立 `.venv` 並裝齊 Python + Remotion 套件＋`typecheck` 驗證）
    - `2-一鍵建置並啟動開機流程.bat` ＋ `bootstrap-windows-pipeline.ps1`（自動補裝環境、檢查 4 個私密憑證檔、驗證 YouTube `AI 條條通` / Threads `@goodday.02270909` / Telegram 連線、建立並啟動兩個開機常駐排程＋Antigravity 開機啟動捷徑、立即發送上線測試訊息到手機 Telegram）
    - `start-tunnel-bot.ps1`（Windows 原生 PowerShell Cloudflare Tunnel 腳本）、`manage-windows-bot.ps1`（狀態／Log／開關／移除管理）、更新 `WINDOWS_MIGRATION_GUIDE.md`
  - **Windows 邊界防呆修復**：
    - `scripts/publish/common.py` 新增 `configure_windows_safe_stdio()`（防止 Windows `cp950` Emoji 報錯與 `pythonw.exe` `sys.stdout is None` 崩潰，自動寫入 `.auth/logs/tgbot.log`）與 `utf8_subprocess_env()`
    - `scripts/capture-muse-settings.mjs` 與 `scripts/capture-muse-tour.mjs` 補齊 Windows Chrome / Edge 自動偵測
    - `scripts/publish/upload-gdrive.py` 新增 `--reauth` 與 `--whoami`
  - **驗證通過**：全部 Python 腳本 `py_compile`、全部 `.mjs` `node --check`、`node scripts/run.mjs py scripts/qa-gates.py --help`、`npm run typecheck` 全數 0 錯誤。
- **Next**: 確認 CK 的 Windows 硬體（有無 NVIDIA 顯卡）、Antigravity 開機自動登入需求與 Tunnel/Polling 偏好，並在 Windows 依序雙擊兩支 `.bat` 即可上線。
- **Blocker**: 無。

### [2026-12-12 18:45] — Telegram 一鍵點選自動喚醒產片／修復 ＋ Windows 跨平台搬家與開機自動作業套件完成
- **Phase**: Phase 9（跨平台遷移與零接觸全自動觸發）
- **Status**: Complete
- **Done**:
  - **Telegram 點選即自動啟動作業**：升級 `scripts/publish/telegram-approval-bot.py` 串接 `agentapi new-conversation`，在手機點選每日話題 `1️⃣`–`5️⃣` 或回覆退件原因時，**立即自動喚醒 Antigravity 新對話開始產片／修復**（無需回電腦手動輸入指令；若本機未開 Antigravity 則自動友善退回存檔提醒）
  - **Mac / Windows 雙平台程式碼相容**：
    - `scripts/publish/common.py` 新增跨平台 `get_py_bin()`（Windows `.venv\Scripts\python.exe`＋macOS `.venv/bin/python`）與 `find_agentapi_bin()`
    - `scripts/auth-login.mjs` 與 `scripts/capture-evidence.mjs` 支援自動偵測 Windows Chrome / Edge 路徑
    - 新建 Windows 免顯卡台灣男聲 TTS 腳本 `scripts/generate-tts-windows.py`（Edge Neural `zh-TW-YunJheNeural`，支援 `--only` 與永久保留雙語 `en` 欄位）並同步更新永久 Skill `.agents/skills/ai-video-production/SKILL.md`
  - **Windows 開機即自動作業套件（`scripts/windows/`）**：
    - `setup-windows.ps1`（一鍵透過 `winget` 裝齊 Node / Python / FFmpeg / `.venv` / Remotion）
    - `install-windows-autostart.ps1`（註冊兩個無黑框 Windows 工作排程器：`AIVideoStudio-TelegramBot` 開機登入自動背景常駐＋斷線重啟、`AIVideoStudio-DailyTopics-0900` 每天 09:00 自動推 5 大 AI 話題）
    - `WINDOWS_MIGRATION_GUIDE.md`（完整 4 步驟中文搬家手冊）
- **Next**: 在 Mac 上重跑一次 `install-bot-autostart.sh` 即可立即生效「點選話題直接開工」；搬家到 Windows 時只要複製 `.env.local` 與 `.auth/google-*.json` 並依序執行兩個 `.ps1` 腳本即完成開機自動作業！
- **Blocker**: 無。

### [2026-12-12 18:08] — 上架成功自動清雲端與本機空間 ＋ Mac 背景常駐安裝腳本完成
- **Phase**: Phase 9（維運自動化收尾）
- **Status**: Complete
- **Done**:
  - 升級 `scripts/publish/telegram-approval-bot.py`：無論是「✅ 核准上架成功」或「❌ 退回重修」，皆自動呼叫 `cleanup_job_assets` 同步刪除 **Google Drive 審片檔與本機成片 MP4**（同步更新永久 Skill `.agents/skills/ai-video-production/SKILL.md`）
  - 已立即清理已上架的本機 `out/ep02-meta-muse-10min-tutorial.mp4`（釋放 132 MB，保留封面圖待手機驗證後補套）
  - 新增一鍵背景常駐腳本 `scripts/publish/install-bot-autostart.sh`（macOS LaunchAgent），無需手動保持終端機視窗即可全天候接收 Telegram 選題、審片與退件指令
- **Next**: 使用者依指南在終端機執行一次 `bash scripts/publish/install-bot-autostart.sh`（或手動跑 `npm run publish:bot:polling`）即完成全自動背景常駐。
- **Blocker**: 無。

### [2026-12-12 17:29] — 品牌全面升級為「AI 條條通 (@ai條條通)」、隱私安全推廣 SEO 標題改版與 v4 重新送審
- **Phase**: Phase 9（品牌定調與最終送審）
- **Status**: Complete
- **Done**:
  - 透過 `upload-youtube.py --reauth --login-hint goodday.02270909@gmail.com` 完成 YouTube OAuth 重新綁定，實測驗證目標頻道為 **`AI 條條通 (@ai條條通)`**（`UCLwhqiK4ZTTIwpTngV1TVkA`）
  - 全面將頻道品牌更名為 **`AI 條條通`**（`episode.json`、`S02` 固定片頭、`Root.tsx` 封面與 Shorts CTA、`common.py`、`.agents/skills/ai-video-production/SKILL.md`）
  - 依「幾個小技巧幫你保住自己的隱私與安全」重寫 YouTube 推薦 SEO 標題：`Meta Muse 必學 5 個安全小技巧！保住隱私不外洩、防誤刷信用卡｜10 分鐘實機教學＋免費 AI 代理設定（AI 條條通）`，並更新 15 個頻道推廣 Tags 與 3 組 A/B 測試標題
  - 重出「AI 條條通」品牌版封面圖（修清折行）、10:38 雙語動態長片與 9:16 雙語 Shorts，並自動上傳至 Google Drive（`https://drive.google.com/file/d/1Z-GQLm98U2ex-xY3hprgsM4WlzlLwx8x/view?usp=drivesdk`）與推播最新 Telegram 審核卡片（`job_id=52ec676a90`）
- **Next**: 請使用者於 Telegram 點擊最新卡片（`job_id=52ec676a90`）的 **「✅ 核准公開」**（終端機保持 `npm run publish:bot:polling` 或 `npm run publish:bot`），即可一鍵實測自動公開上架至 **`AI 條條通`**！
- **Blocker**: 無。

### [2026-12-12 15:57] — 建置退件自動刪雲端與本機＋回饋工單閉環、每日 5 大熱門 AI 話題選題推播與 `ai-video-production` 永久 Skill
- **Phase**: Phase 9（自動化營運閉環與 Skill 沉澱）
- **Status**: Complete
- **Done**:
  - **退回重修自動刪除＋回饋修復閉環**：
    - `scripts/publish/upload-gdrive.py` 新增 `--delete <file_id...>` 支援刪除 Google Drive 審片檔與封面
    - `scripts/publish/submit-for-review.py` 改為傳遞 `drive_file_id` 與 `thumbnail_file_id` 存檔至 `.auth/pending-jobs.json`
    - `scripts/publish/telegram-approval-bot.py` 按下「❌ 退回重修」即同步刪除 **Google Drive 雲端檔＋本機成片 MP4**，並以 `force_reply` 回收不核准原因至 `.auth/revision-requests.json` 與 `episodes/<id>/REVISION_NOTES.md`；另新增 `/topics`、`/status` 指令與每日選題按鈕處理
  - **每日 5 大熱門 AI 話題選題推播**：
    - 新建 `scripts/publish/daily-ai-topics.py`（`npm run topics:daily`），即時抓取 Google News 台灣 AI、TechNews、iThome、TechCrunch、The Verge 五大來源評分去重，推播 5 按鈕選題卡至 Telegram；點選後自動鎖定至 `.auth/selected-topic.json` 與 `episodes/NEXT_TOPIC_BRIEF.md`
  - **沉澱永久影片製作 Skill**：
    - 建立工作區 Skill `.agents/skills/ai-video-production/SKILL.md`，完整記錄今日 9 大實戰鐵律（Audio-First 純聲紋、00:00 片頭＋4 鍵片尾、反靜態 `focusSteps` 移動紅框與實體資料夾動畫、防個資外洩／防自動上傳／防盜刷三防線、100% 中英雙語字幕、YouTube SEO 推薦標題公式、Gate 1A–3B 視覺抽檢、退件刪除回饋閉環與每日選題啟動）
- **Next**: 請使用者於 Automations Dashboard 啟用 **`Daily Top-5 AI Video Topics`**（每日 09:00 `Asia/Taipei` 自動推播），並保持 `npm run publish:bot:polling`（或 `npm run publish:bot`）監聽即可在手機完成選題、審片核准上架或退件自動刪除＋回饋修復。
- **Blocker**: 無。

### [2026-12-12 15:52] — v3 全面動態化升級：防盜刷 `S05C` 新章節、`S03/S05/S05B/S06/S07/S13` 移動紅框與微動畫、9:16 動態雙語 Shorts 與全線 100% 中英對照
- **Phase**: Phase 9（v3 成片與短影音全面動態化升級）
- **Status**: Complete
- **Done**:
  - 擷取真實繁中 `設定 ➜ 數位錢包` 截圖（`public/episodes/ep02-meta-muse/real-ui/real-10-settings-wallet.png`，0 個資外洩），新增獨立章節 **`S05C`（防盜刷與重大出包設定）** 實機示範不綁主力卡、清查「預先核可的購買」、「安全儲存空間」禁存網銀電商密碼與 4 大出包雷區紅盾
  - 升級 `TutorialStepCard.tsx` 支援 `focusSteps`（紅框隨旁白平滑移動、點擊藍色開關變灰 OFF、多頁實機自動換頁、4 大紅盾警示卡）與 `motionStory: 'download-compare'`（`S03` 三段防山寨打叉／三端同步／台灣免 VPN 動畫）
  - 升級 `AnalogyStage.tsx`（`S06` 雲端小電腦加入環繞任務氣泡、手機休眠 100% 不掉電 HUD、右側原理卡片輪播亮框）與 `ShortsVideo.tsx`（9:16 短影音加入脈動貼紙、逐條亮框音效與中英雙語字幕）
  - 修復 `scripts/generate-qwen-tts.py` 永久保留字幕 `en` 欄位，合成 `S05C.mp3`（36.99s），全片 18 幕 100 句 100% 中英對照（0 遺漏），Gate 1A / 2 / 3A 與 8 張關鍵幀視覺抽檢全數通過
  - 輸出最新版長片 `out/ep02-meta-muse-10min-tutorial.mp4`（132 MB，10:38）與短影音 `out/ep02-meta-muse-shorts.mp4`（7.0 MB，54.6s），同步更新 `YOUTUBE_PUBLISH_PACK.md` 18 章節時間軸，並成功上傳至 Google Drive（`https://drive.google.com/file/d/17GNOnYV8Hvl9eTBdopCQLYDHBk0ENlKa/view?usp=drivesdk`）與推播最新 Telegram 審核卡片（`job_id=9132bcfbd0`）
- **Next**: 請使用者觀看 Telegram 最新卡片（`job_id=9132bcfbd0`）預覽 v3 成片與本機 Shorts，滿意即可開啟 `npm run publish:bot:polling`（或 `npm run publish:bot`）按按鈕自動上架。
- **Blocker**: 無。

### [2026-12-12 14:37] — 全片 94 句中英雙語字幕升級 ＋ YouTube SEO／推薦演算法標題與標籤全面最佳化
- **Phase**: Phase 9（雙語字幕與 YouTube SEO 強化）
- **Status**: Complete
- **Done**:
  - 升級 `src/types.ts`（`CaptionCue.en`）、`src/EpisodeVideo.tsx`（轉發 `en`）與 `src/components/SubtitleBar.tsx`（上排粗體繁中＋下排精簡自然英文、雙語重點亮黃、安全區零重疊）
  - 為 `episodes/ep02-meta-muse-10min/episode.json` 全部 **94 句旁白字幕**補齊自然英文翻譯，並通過 `tsc --noEmit` 與 `S04`/`S05B` 視覺抽檢
  - 調研 Meta Muse YouTube 搜尋與推薦趨勢，重構 `episodes/ep02-meta-muse-10min/YOUTUBE_PUBLISH_PACK.md`：
    - 主推 SEO × 推薦引擎標題：`Meta Muse 免費 AI 代理完整教學！開用前必關 2 個防外洩開關，關掉手機照樣幫你比價、寄晨報（2026 實機設定）`
    - 附 3 組 YouTube Studio A/B 測試備選標題、SEO 前兩行置頂簡介、17 個精準章節時間軸與 15 個中英高搜尋量 Tags（並修復 `scripts/publish/common.py` 標籤尾端換行清除）
  - 重新渲染最終 1080p MP4（`out/ep02-meta-muse-10min-tutorial.mp4`，125.9 MB，10:01），抽幀實檢 `02:25` 確認雙語字幕與畫面完美呈現
  - 自動上傳最新版成片至 Google Drive 審片匣（`https://drive.google.com/file/d/1jxZmyavLoQYTAZuTab8od0jbvST19B-6/view?usp=drivesdk`）並推播最新 SEO 標題審核卡片至 Telegram（`job_id=9861da1a84`）
- **Next**: 使用者於 Telegram 審片後，啟動 `npm run publish:bot:polling`（或 `npm run publish:bot`）並點擊核准按鈕，即可自動以最新 SEO 標題＋15 個標籤上架 YouTube 並同步發布 Threads 導流貼文。
- **Blocker**: 無。

### [2026-12-12 14:21] — S04 三大資料夾動態動畫＋全片教學步驟亮框升級，並全線跑通 Drive ➜ Telegram 互動審核卡片推送
- **Phase**: Phase 9（成片動態細節打磨與送審實測）
- **Status**: Complete
- **Done**:
  - 升級 `src/types.ts`、`src/EpisodeVideo.tsx`、`src/components/TutorialStepCard.tsx` 與 `episodes/ep02-meta-muse-10min/episode.json`：
    - `S04` 新增 **Soul 個性設定卡（3 標籤隨旁白彈出＋音效）** → **手勢游標點擊實機「＋建立空間」＋波紋** → **3 張實體資料夾卡（上班晨報／網購比價／旅遊吃喝）依序彈出** → **游標點開「網購比價」發光浮起與完成提示**
    - 全片所有 `TutorialStepCard` 右側步驟卡片新增隨時間軸輪播亮起的 `▶ 重點說明` 光暈框與底部指令卡脈動強調
  - 通過 `tsc --noEmit` 與 4 個關鍵時間點視覺抽檢，重出最終 1080p MP4（`out/ep02-meta-muse-10min-tutorial.mp4`，124.3 MB，10:01）並抽幀實檢 `01:36` 確認無誤
  - 成功端到端跑通 `submit-for-review.py`：自動上傳新版 MP4 至 Google Drive 審片匣（`https://drive.google.com/file/d/1-AP3JWluQFqWoAHf3dYPcXiQJcj6K0Zs/view?usp=drivesdk`）並成功推播互動按鈕卡片至 Telegram `@ck_video_review_bot`（`job_id=88dde77547`）
- **Next**: 使用者可在 Telegram 預覽影片；如要實測點按鈕自動上傳 YouTube＋Threads，於終端機啟動 `npm run publish:bot:polling`（或安裝 `cloudflared` 後跑 `npm run publish:bot`）再點 Telegram 核准按鈕即可。
- **Blocker**: 無。

### [2026-12-12 14:06] — Phase 9 完成：EP02 v2 10 分 01 秒實機截圖＋防個資外洩升級成片渲染、視覺質檢與 Google Drive 審片匣上傳完成
- **Phase**: Phase 9 (09-01 / 09-02 / 09-03 Complete)
- **Status**: Complete
- **Done**:
  - **實機繁中截圖（09-01）**：透過本機持久化登入與 `--mask-pii` 擷取 9 張真實繁體中文 `muse.ai` 操作介面截圖（`public/episodes/ep02-meta-muse/real-ui/`），視覺確認 0 個資外洩；另產出 3 張 3D 皮克斯情境插畫（`story-morning-brief.png`、`story-captcha-pause.png`、`story-privacy-shield.png`）
  - **EP02 v2 完整重製與品管（09-02）**：
    - `00:00` 固定片頭直出（`S02` 4.5s「十分鐘讓你了解最新的 AI」），結尾改為 4 鍵動態片尾（`S16` 按讚／訂閱／分享／小鈴鐺）
    - 新增 `S05`＋`S05B` 兩大防個資外洩實機教學（`設定 ➜ 資料控制項` 關掉「協助改善我們的 AI 模型」＋「重設 Muse」；`設定 ➜ 瀏覽器` 鎖死「填入已儲存的憑證／下載檔案／上傳檔案 ➜ 詢問」；`設定 ➜ 權限` 設為「一律詢問」＋右側指紋「身分 ➜ 記憶」清理）
    - 僅針對變更幕（`--only S05,S05B,S16`）重算 MLX 本地聲紋配音，總長精準 **10 分 01 秒（601.14s）**，Gate 1A / Gate 2 / Gate 3A / `tsc --noEmit` 全數 0 錯誤通過
    - 執行 10 張 `remotion still` 關鍵幀視覺抽檢，修正 `TutorialStepCard.tsx` `focusBox` 紅框標籤在靠右／頂部位置的防裁切對齊，複檢全數通過
    - 完成 1080p 30fps 成片渲染：`out/ep02-meta-muse-10min-tutorial.mp4`（91.7 MB），並用 `ffprobe`＋抽幀實檢 `00:02`、`02:25`、`09:56` 確認無誤，同步更新 `episodes/ep02-meta-muse-10min/YOUTUBE_PUBLISH_PACK.md` 精準 17 章節時間軸
  - **雲端審片與自動發布管線（09-03）**：
    - 拆分 Google Drive 與 YouTube OAuth Token 解決 `400 invalid_request` Scope 衝突，完成 Drive OAuth 授權（`.auth/google-drive-token.json`），並已實傳 EP02 v2 至 Google Drive `AI-Video-Studio-審片匣`（`https://drive.google.com/file/d/1c7Ko-oKrs0yc7faH3i2P-HuTS3lzwoWM/view?usp=drivesdk`）
    - 修正 `telegram-approval-bot.py` 改用 HTML 安全跳脫防標題特殊字元錯誤，並將 `package.json`（`publish:bot:polling`）與 `start-tunnel-bot.sh` 統一導向 `.venv/bin/python`
- **Next**: 使用者在手機 Telegram 打開 `@ck_video_review_bot` 按一次 **Start（開始）**，接著跑 `npm run publish:review`（或重送卡片）即可於手機點擊核准按鈕，搭配 `npm run publish:bot`（Cloudflare Tunnel）或 `npm run publish:bot:polling` 自動完成 YouTube 上傳（首次會跳一次 YouTube OAuth 授權）＋ Threads 導流發文。
- **Blocker**: 無（僅待使用者於 Telegram 對 `@ck_video_review_bot` 點一次 `/start` 啟用私訊對話）。

### [2026-12-12 09:11] — 建立安全持久化登入、截圖 PII 自動打碼與 Google Drive ➜ Telegram (Cloudflare Tunnel) ➜ YouTube + Threads 發布管線
- **Phase**: Phase 9 (09-01 / 09-03 基礎設施完成)
- **Status**: In progress（待使用者本機登入 Muse 與填入 `.env.local`）
- **Done**:
  - 更新 `.gitignore` 永久隔離 `.env.local`、`.auth/`、OAuth 憑證與瀏覽器登入 Cookie
  - 建立零敏感資訊範本 `.env.local.example` 與空白本機設定檔 `.env.local`
  - 建立 `scripts/auth-login.mjs`（`npm run auth:muse`）：互動開啟 Chrome 獨立設定檔 `.auth/browser-profile` 登入 Muse（零明文密碼）
  - 升級 `scripts/capture-evidence.mjs` 支援 `--profile=.auth/browser-profile` 與 `--mask-pii`（截圖前自動 DOM 模糊所有 Email、電話、頭像與 `.env.local` 指定字詞）
  - 建置完整發布管線 `scripts/publish/`：`common.py`、`upload_gdrive_helper.py`、`upload-gdrive.py`、`upload-youtube.py`、`post-threads.py`、`telegram-approval-bot.py`（支援 Cloudflare Tunnel Webhook ＋ Secret Token 驗證 ＋ Long-Polling 備援）、`start-tunnel-bot.sh`、`submit-for-review.py`、`SETUP_GUIDE.md`，全部通過 `py_compile` 語法驗證
  - 同步更新 `docs/pipeline-architecture.html` 納入 Stage 7–9 雲端審核與多平台導流架構
- **Next**: 請使用者執行 `npm run auth:muse` 完成一次登入並填好 `.env.local`，接著即自動實抓 Muse 真實設定截圖、把固定片頭移至 `00:00` 並補齊「防個資上傳與資料外洩 5 層防禦」章節重出 EP02，最後實測 Drive → Telegram → YouTube + Threads 全自動發布。
- **Blocker**: 等待使用者本機完成 `npm run auth:muse` 登入與填入 `.env.local` Token。

### [2026-12-12 08:57] — Phase 8 完成：互動架構 HTML 手冊 ＋ 固定片頭／片尾動畫 ＋ EP02 10 分鐘手把手設定教學完整成片
- **Phase**: Phase 8
- **Status**: Complete
- **Done**:
  - **互動式流程架構 HTML 手冊**：建立 `docs/pipeline-architecture.html`，完整呈現 10 階段互動流水線、本機（MLX / Remotion / ffprobe）與雲端／原生 AI Web 版模型分工表、10 分鐘實戰教學結構圖與可一鍵複製的 Gate 1B / 3B 審查 Prompt
  - **全頻道永久固定片頭／片尾與步驟教學元件**：
    - `src/components/ChannelIntro.tsx`（3.5s 動感品牌片頭）並輸出獨立檔 `out/channel-intro-fixed.mp4`
    - `src/components/ChannelOutro.tsx`（12.3s 按讚👍／訂閱／小鈴鐺🔔搖晃響鈴動態點擊動畫＋雙片尾推薦框）並輸出獨立檔 `out/channel-outro-fixed.mp4`
    - `src/components/TutorialStepCard.tsx`（支援真實官網截圖＋互動設定開關面板＋照打指令框）
  - **真實官網截圖升級**：將 `scripts/capture-evidence.mjs` 升級為原生 Node 24 Chrome DevTools Protocol（零額外 npm 依賴、不卡 SPA 動畫），實抓 `ai.meta.com/muse/` 官方首頁與真實 Muse 介面截圖（`real-meta-muse.png`、`real-meta-muse-features.png`）
  - **EP02 10 分鐘實戰設定教學完整成片**：
    - 涵蓋防山寨下載、Soul 個性與 Spaces 分類、Data Controls & Always ask 安全開關、Connectors 串接、5 大必開功能（早安晨報／momo & PChome 降價雷達／IG 靈感地圖／週末餐廳先篩後訂／Activity Log & Sentinel 總控台）與 3 大避坑邊界
    - 通過 Gate 1B 複審 **94/100**、Audio-First `Qwen3-TTS` 一次零重試合成 **9 分 25 秒（565.32s）**、Gate 2 全數 0 錯誤 0 靜音、關鍵幀視覺抽檢修正 `objectFit: 'contain'` 防官網截圖裁邊
    - 最終輸出：`out/ep02-meta-muse-10min-tutorial.mp4`（1080p 30fps）＋ `episodes/ep02-meta-muse-10min/YOUTUBE_PUBLISH_PACK.md`
- **Next**: 請使用者於本機開啟 HTML 手冊與 9 分 25 秒正式成片驗收；未來做 EP03 直接複用同一套固定片頭、片尾與教學元件。
- **Blocker**: 無。

### [2026-12-12 08:27] — Phase 5～7 全線打通並交付 EP02 完整成片套組（1080p 正片 + 9:16 Shorts + 封面 + 上架文字包）
- **Phase**: Phase 5 / Phase 6 / Phase 7
- **Status**: Complete
- **Done**:
  - **Phase 5 通用引擎升級**：新增 8 個可重複複用視覺元件（`MicroBumper`、`BeforeAfterSplit`、`AnalogyStage`、`PhoneChatMockup`、`ImpactMeterCard`、`MythVsFactCard`、`KenBurnsEvidenceLayer`、`ThumbnailCanvas`）＋ `ShortsVideo` 9:16 自動切片元件＋ `scripts/generate-sfx.py` 產製 4 個免版權 UI 音效＋ `EpisodeVideo.tsx` 轉場 SFX 與 BGM 自動閃避（Audio Ducking）＋ `scripts/capture-evidence.mjs`
  - **Phase 6 多 Agent 質檢閘門**：實作 `scripts/qa-gates.py`（Gate 1A/2/3A 確定性腳本）與 `pipeline/rubrics/{mom-test-critic,visual-qa-critic}.md`（Rubric 評分卡與 `max_retries=2` 熔斷機制）
  - **Phase 7 EP02 端到端實戰（Meta Muse 台灣上線）**：
    - Gate 1A（0 錯誤 0 警告）＋獨立 Gate 1B《老媽測試 & 事實核查 Critic》（初審 79/100 攔截 6 項過度承諾與用語問題 → 修正後複審 **96/100** 通過）
    - Audio-First 本地 `Qwen3-TTS 1.7B Base`（沿用 `public/voices/anchor.wav`）一次零重試完成全 9 幕配音（`178.45s` / 2 分 58 秒），通過 Gate 2（全場 4.63～5.32 字/秒、0 異常靜音）與 Gate 3A（0 錯誤）
    - 生成 4 張無亂碼 3D 視覺與封面底圖，經獨立 Gate 3B 視覺質檢攔截並修清 5 處排版裁切（含繁中 `paintOrder: stroke fill` 描邊、S01 16:9 防裁切、S03 證據紅框、S06 單行對話氣泡、Shorts 底部避開手機 UI）
    - 最終輸出：`out/ep02-meta-muse.mp4`（1080p 30fps 橫版正片）、`out/ep02-meta-muse-shorts.mp4`（1080×1920 豎版 Shorts）、`out/ep02-meta-muse-thumbnail.png`（1280×720 封面圖）、`episodes/ep02-meta-muse/YOUTUBE_PUBLISH_PACK.md`
- **Next**: 請使用者進行「確認點 B」抽看成片與聽感；滿意即可直接上架 YouTube，或依回饋微調任意單幕（30 秒內重出）。
- **Blocker**: 無。

### [2026-12-12 08:10] — 定調大眾向 AI 資訊全自動多 Agent 影片工廠架構，註冊 Phase 5～7 Roadmap
- **Phase**: Phase 5 Planning（規格定調＋獨立紅隊審查完成）
- **Status**: Complete
- **Done**:
  - 呼叫獨立 `Architecture & Audience Critic` Subagent 完成架構紅隊審查，納入 4 項關鍵修正：Audio-First 時序、Playwright 網頁證據＋SFX/Ducking 過 YPP 審查、砍掉片頭目錄改 5 秒痛點冷開場、收斂為確定性程式碼閘門＋2 道獨立 Rubric AI 審查官（`max_retries=2` 熔斷）
  - 確認使用者定調：繁體中文＋台灣自然口語、沿用 `public/voices/anchor.wav` 聲紋、零額外費用本地渲染與 3D 運鏡、僅保留 2 個輕量人工確認點（題材 3 選 1＋最終成片抽看）
  - 更新 `ROADMAP.md` 註冊 Phase 5（6 大通用元件＋微片頭＋Shorts＋Playwright 證據）、Phase 6（確定性程式碼閘門＋雙審查官 Rubric）、Phase 7（EP02 端到端完整成片）
- **Next**: 等待使用者於確認點 A 選定 EP02 題材（3 選 1）後，啟動 Phase 5 元件與管線實作並直接跑出 EP02 完整成片。
- **Blocker**: 等待確認點 A 選題。

### [2026-12-02 23:31] — 切換為純聲紋向量模式徹底斷根開頭「班」雜音，重出兩支最終版 1080p MP4
- **Phase**: Phase 4（音質根治與最終輸出）
- **Status**: Complete
- **Done**:
  - 查核 `mlx_audio/tts/models/qwen3_tts/qwen3_tts.py`（`_generate_icl` 行 2516–2534），確認傳入 `ref_text` 會觸發 ICL 拼接解碼並按比例裁切，導致 `anchor.wav` 尾音節「班」（約 0.25s）滲入每段新音檔開頭
  - 改採純聲紋向量模式（僅傳 `--ref-audio public/voices/anchor.wav`，不傳 `--ref-text`），從架構上完全杜絕參考音檔字詞滲漏，並保留 `zhconv` 背景 `zh-hans` 字形轉換與英文縮寫發音映射（畫面字幕維持 100% 繁體）
  - 同步更新 `package.json` 的 `tts:clone` 與 `tts:trailer` 腳本作為之後每集預設工作流
  - 重跑並抽聽驗收兩支影片後完成 1080p 30fps H.264 輸出：
    - `out/channel-trailer-30s.mp4`（3.8 MB，813 幀，27.1 秒）
    - `out/ep01-php2shell.mp4`（25.0 MB，4,870 幀，2 分 42 秒）
- **Next**: 請使用者驗收片頭（通用套版）與 EP01 正式片；依回饋微調片頭套版元素，確認無誤後即可推送至 GitHub `WorkingHard`

### [2026-12-02 23:05] — 修復 Voice Clone 開頭「班」＋繁體誤唸問題，重出兩支 1080p MP4 並完成全 12 幕聽測驗收
- **Phase**: Phase 4（音質修正與重新輸出）
- **Status**: Complete
- **Done**:
  - 根因 1：`public/voices/anchor.wav` 原切片止於 `10.95s`，切斷參考稿尾字「班」（實際結束於 `11.184s`），導致每段開頭多唸「班」；改依 `ffmpeg silencedetect` 靜音邊界重切為 `0.78s–11.35s`（10.57s）
  - 根因 2：`Qwen3-TTS` 遇到部分繁體字形會誤唸（如餐廳→餐天、廚房→喬房、鍋鏟→窩仙、員工→雲公、編號→電號、重啟確認→中起插卡切）；於 `.venv-mlx` 安裝純 Python `zhconv` 並在 `scripts/generate-qwen-tts.py` 背景僅對 TTS 輸入做 `zh-hans` 字形轉換（台灣用語與畫面繁體字幕完全不動），同步加入 `ASLR`、`WAF`、`php.ini`、`libphp.so`、`zval` 發音映射
  - 全 12 幕（`S01`–`S12`）與頻道介紹 3 幕（`T01`–`T03`）逐段聽測確認零誤唸、零雜音後重新渲染 1080p 30fps MP4：
    - `out/ep01-php2shell.mp4`（22.5 MB，4,246 幀，2 分 21 秒）
    - `out/channel-trailer-30s.mp4`（3.3 MB，674 幀，22.5 秒）
  - 通過 `npm run typecheck`
- **Next**: 可直接播放驗收兩支修正版 MP4 並上架 YouTube；如需將今日全部更新推送至 GitHub `WorkingHard`，待使用者確認後執行 commit/push

### [2026-12-02 22:49] — 完成頻道 30 秒介紹預告片（版本 B）並輸出 1080p MP4
- **Phase**: Phase 4（額外交付）
- **Status**: Complete
- **Done**:
  - 建立 `episodes/channel-trailer/episode.json`（版本 B 口語腳本，3 幕：AI 更新焦慮 → 頻道 3 大重點 → 訂閱收尾）並於 `src/Root.tsx` 註冊 `Channel-Trailer-30s`
  - 以鎖定的台灣男聲（`public/voices/anchor.wav`）透過 `Qwen3-TTS 1.7B Base` 合成旁白（23.90s）並混入輕快 BGM
  - 7 秒完成 1080p 30fps 輸出：`out/channel-trailer-30s.mp4`（3.5 MB，717 幀）
- **Next**: 可直接播放驗收並設為 YouTube 頻道首頁預告片；如需將今日全部程式與腳本更新推送至 GitHub，隨時執行 commit/push

### [2026-12-02 22:33] — EP01 PHP2Shell 正式 1080p MP4 成片輸出完成！
- **Phase**: Phase 4
- **Status**: Complete
- **Done**:
  - 修正 S05／S07「鑰匙」發音（透過 `TAIWAN_TTS_FIXES` 與 `--only S05,S07` 單幕快速重算，字幕維持繁體「鑰匙」）
  - 以 `npm run render:ep01` 完成正式 1080p 30fps H.264 成片渲染：`out/ep01-php2shell.mp4`（22.7 MB、4,296 幀、2 分 23 秒，耗時 42 秒完成）
  - 更新 `ROADMAP.md` 標記 Phase 1～4 全部完成
- **Next**: 可直接播放驗收 `out/ep01-php2shell.mp4` 上架 YouTube，或同步推送今日程式碼更新至 GitHub；後續做 EP02 只需複製 `episodes/ep01-php2shell/` 並跑 `npm run tts:clone`＋`npm run render:ep01`

### [2026-12-02 22:21] — 完成 Qwen3-TTS 1.7B Base 台灣男聲複製（全 12 幕鎖定單一聲線，總長 2 分 24 秒）
- **Phase**: Phase 4
- **Status**: Ready for Final Review & MP4 Render
- **Done**:
  - 從使用者提供的台灣男主播音檔擷取 9.9 秒純淨參考片段 `public/voices/anchor.wav`（`00:01–00:11`，24kHz mono WAV）
  - 下載 `mlx-community/Qwen3-TTS-12Hz-1.7B-Base-8bit` 並以 `--mode voice_clone --tempo 1.00` 一次性零重試完成全 12 幕語音合成（總長 **2 分 24 秒 / 144.45s**），徹底消除大陸腔、廣東話飄移與吼叫感
  - 已自動同步每幕秒數、S02 反轉切點、字幕時間軸到 `episode.json` 並於 `package.json` 新增 `npm run tts:clone` 永久複用此聲線
  - 通過 `npm run typecheck`
- **Next**: 使用者在 Remotion Studio 試看試聽完整版（3D 餐廳場景＋BGM＋複製台灣男聲），確認滿意後執行 `npm run render:ep01` 輸出 1080p MP4 並推上 GitHub

### [2026-12-02 21:28] — 完成 ComfyUI 本機 ACE-Step 1.5 背景音樂＋3 張 FLUX.2 Klein 4B 皮克斯 3D 劇場圖＋Voice Clone 管線
- **Phase**: Phase 4
- **Status**: In progress（視覺、BGM、3D 餐廳劇場圖與動態運鏡全部就緒，等待使用者放入 5～10 秒台灣男主播參考音檔執行 `Qwen3-TTS Base` 聲音複製）
- **Done**:
  - 呼叫本機 ComfyUI `ace_step_1.5_turbo_aio` 生成 90 秒輕快背景音樂 `public/episodes/ep01-php2shell/bgm.mp3`（2.84 MB）並整合至 `EpisodeVideo.tsx` 循環混音（`volume=0.11`）
  - 驗證 `wan2.2_ti2v_5B_fp16` 在 MPS 上發生 fp16 溢位雜訊，改呼叫本機 ComfyUI `flux-2-klein-4b`（4 步極速）生成 3 張 1280×720 皮克斯風格 3D 餐廳場景圖（`S03 廚房爆單`、`S05 5 號桌鑰匙`、`S10 全體換班`）並全部視覺驗收通過
  - 升級 `VideoStoryCard.tsx` 支援 `imagePath` 搭配平滑 Ken Burns 運鏡＋S03 警報震動效果
  - 升級 `scripts/generate-qwen-tts.py` 支援 `--mode voice_clone`（`Qwen3-TTS-12Hz-1.7B-Base-8bit` + `--ref-audio` / `--ref-text`）
- **Next**: 使用者放入 5～10 秒台灣新聞男主播參考音檔至 `public/voices/anchor.*`，立即執行 `--mode voice_clone` 鎖定台灣主播聲線跑完全 12 幕，最後輸出 1080p MP4 並推上 GitHub

### [2026-12-02 00:43] — 記錄試聽結果並同步至 GitHub，明天續做台灣男主播聲線
- **Phase**: Phase 4
- **Status**: Paused（畫面、腳本、字幕、Remotion 元件庫與 ComfyUI Wan 2.2 提示詞全數就緒；僅待定案最終台灣男主播聲音）
- **Done**:
  - 試聽記錄（避免明天重複踩雷）：
    - `Kokoro v1.0 / v1.1-zh`：唸法偏一個字一個字、不夠連貫
    - `Qwen3-TTS CustomVoice (dylan)`：北京腔；`uncle_fu`：語氣偏用吼的太用力
    - `Qwen3-TTS VoiceDesign`：中文提示容易飄成廣東話或音色過粗
  - 畫面與腳本已確認定版方向：
    - S01 先講技術原版 → S02 反轉「是不是完全聽不懂？」＋6 格技術↔餐廳對位表 → 3 段穿插餐廳小劇場（支援 ComfyUI `Wan 2.2` 短片替換）→ 3 行實作排查與換班重啟
    - 活潑彩底粗框漫畫風版面（`theme.ts` / `ExplainerLayout.tsx`）
    - 字幕乾淨不顯示注音，破音字注音僅背景給 TTS 使用（`SubtitleBar.tsx`）
    - 自然口語精簡版（拿掉 AI 套話與自誇好笑，總長約 3 分 19 秒）
  - 已更新狀態並推送至 GitHub (`chikai0712/WorkingHard`)
- **Next（明天接續）**:
  - 台灣新聞男主播聲音解決方案（三選一，不再試預設大陸腔模型）：
    1. 用 5～10 秒喜歡的台灣男主播音檔，透過 **`Qwen3-TTS Base` 聲音複製（Voice Clone）** 或 **聯發科 `BreezyVoice`** 鎖定單一固定台灣聲線
    2. 登入 ComfyUI Desktop，直接用 `FishAudioTextToSpeech` / `BreezeTextToSpeech` 跑 [VOICEOVER_FOR_COMFY.txt](episodes/ep01-php2shell/VOICEOVER_FOR_COMFY.txt) 後執行 `npm run audio:sync`
    3. （選配）同步用 ComfyUI `wan2.2_ti2v_5B_fp16` 生 3 段 5 秒餐廳小劇場短片（[COMFY_VIDEO_PROMPTS.md](episodes/ep01-php2shell/COMFY_VIDEO_PROMPTS.md)），最後執行 `npm run render:ep01` 輸出 1080p MP4
- **Blocker**: 待定案台灣新聞男主播參考聲線或 ComfyUI 登入

### [2026-12-02 00:25] — 完成 Qwen3-TTS 1.7B VoiceDesign 精簡有力台灣男聲版（3 分 19 秒）
- **Phase**: Phase 4
- **Status**: Complete（12 幕精簡版台詞＋VoiceDesign 台灣男聲無誤完成，總長 3 分 19 秒）
- **Done**:
  - 精簡全 12 幕口播台詞約 30%，語句直接切重點、搭配 `1.08x` 明快節奏
  - 下載並切換至 `mlx-community/Qwen3-TTS-12Hz-1.7B-VoiceDesign-8bit`，指定道地台灣男聲、無捲舌大陸腔、簡潔有力語氣；加上 `max_tokens` 上限、`repetition_penalty=1.08` 與時長防重試保護
  - 一次性零重試完成全 12 幕語音合成（198.75s / 3 分 19 秒）並自動同步至 `episode.json` 與 `voiceover.mp3`，通過 `tsc --noEmit`
- **Next**: 請使用者在 Remotion Studio 重新整理試聽台灣男聲與 3 分 19 秒精簡節奏；確認滿意後即可執行 `npm run render:ep01` 輸出 1080p MP4 成片

### [2026-12-02 00:12] — 升級本機 Qwen3-TTS 1.7B MLX 自然流暢男聲（dylan）完成全 12 幕替換
- **Phase**: Phase 4
- **Status**: Complete（5 分 11 秒全 12 幕 Qwen3-TTS 1.7B 自然男聲完成，Metal GPU 本地離線運行）
- **Done**:
  - 建立 Python 3.14 `.venv-mlx` 並安裝 `mlx-audio 0.6.9` + `mlx 0.32.5` + `mlx-metal 0.32.5`
  - 下載 `mlx-community/Qwen3-TTS-12Hz-1.7B-CustomVoice-8bit` 並撰寫 `scripts/generate-qwen-tts.py`（支援自然語氣 `instruct` 指令、自動修剪頭尾靜音、YouTube -16 LUFS 音量標準化）
  - 使用男聲 `dylan` 完成全 12 幕（32 句）語音合成，總長 **5 分 11 秒（311.13s）**，逐句時長檢查全數正常並已自動同步至 `episode.json` 與 `voiceover.mp3`
- **Next**: 請使用者在 Remotion Studio 試聽 `Qwen3-TTS (dylan)` 音質；如需換成沉穩大叔音 `uncle_fu`、清爽男聲 `eric` / `ryan` / `aiden`，只要執行 `npm run tts:qwen -- --speaker eric` 即可一鍵切換

### [2026-12-02 00:00] — 修正字幕乾淨度、全面去 AI 感口語化、升級 Kokoro v1.1-zh 原生中文男聲
- **Phase**: Phase 4
- **Status**: Complete（4 分 50 秒全 12 幕自然口語男聲完成）
- **Done**:
  - 修改 `SubtitleBar.tsx`：畫面字幕完全隱藏 `(注音)` 標記與破音字著色（注音僅在背景給 TTS 合成用，避免誤導觀眾重點）
  - 全面重寫 `episode.json`、`SCRIPT.md`、`VOICEOVER_FOR_COMFY.txt` 為真實台灣工程師聊天口語（拿掉 AI 套話與「好笑／爆笑」自誇）
  - 下載並切換至專修中文腔調的 `kokoro-int8-multi-lang-v1_1`（原生中文男聲 `sid=60`），清除括號與漏字造成的中途斷訊，重新合成 4 分 50 秒（289.66s）全集旁白
- **Next**: 在 Remotion Studio 試聽 Kokoro v1.1-zh 原生中文男聲與新口語節奏；如需進一步換成真人等級台灣腔，可直接用 ComfyUI `FishAudio` / `Breeze` 生成後執行 `npm run audio:sync`

### [2026-12-01 23:43] — 完成硬核開場反轉＋餐廳對位表＋活潑彩底粗框漫畫風＋注音破音字校正
- **Phase**: Phase 4
- **Status**: Complete（4 分 26 秒全 12 幕自然男聲與視覺全部驗收通過）
- **Done**:
  - S01 先講硬核標準技術原理（`CVE-2026-109618` / `109619`、`multipart/form-data`、`OOM longjmp()`、`Worker UAF`、`libphp.so` ASLR、`zval` RCE），S02 接誇張震動反轉「**都聽不懂對不對？！**」＋ 6 格一對一「技術名詞 ↔ 餐廳角色」對位表（`MappingBoardCard.tsx`）
  - 全面升級為活潑彩底動態幾何背景＋粗黑框硬陰影 Pop-Editorial 版面＋右上角誇張印章（`popStamp`）
  - 升級 `SubtitleBar.tsx` 支援 `<ruby>` 注音標註與黃底重點詞高亮；升級 `generate-voiceover.py` 自動依 `字(注音)` 映射正確發音（修正 `行(ㄏㄤˊ)` 不再誤唸 `ㄒㄧㄥˊ`）
  - 重新合成全 12 幕自然男聲（266.56s / 4 分 26 秒），渲染 4 張 1080p 畫面視覺驗收通過並修正 S03 警報燈高度
- **Next**: 在 Remotion Studio 試看新版 `EP01-PHP2Shell-Preview` 與 `EP01-PHP2Shell-Full`，確認滿意後可執行 `npm run render:ep01` 輸出 MP4 或先用 ComfyUI Wan 2.2 換入 3 段搞笑短片

### [2026-12-01 23:23] — 完成輕鬆搞笑小白版＋3 段小劇場影片穿插＋Kokoro v1.0 自然男聲合成
- **Phase**: Phase 4
- **Status**: Complete（4 分 21 秒自然男聲全集可直接在 Remotion Studio 有聲播放，並可隨時替換 ComfyUI Wan 2.2 真實短片）
- **Done**:
  - 安裝 `sherpa-onnx` + `zhconv` 並下載 `kokoro-int8-multi-lang-v1_0` 本機離線神經網路中文語音模型（`sid=50` `zm_yunxi` 輕鬆自然男聲）
  - 新增 `src/components/VideoStoryCard.tsx`，在 12 幕時間軸中穿插 3 段餐廳搞笑小劇場（S03 廚房爆單跳窗、S05 5 號桌舊便條、S10 全體換班），未放影片前自動呈現動態搞笑漫畫版，放入 Wan 2.2 MP4 後自動無縫播放
  - 撰寫 `episodes/ep01-php2shell/COMFY_VIDEO_PROMPTS.md`（專為本機 ComfyUI 已下載的 `wan2.2_ti2v_5B_fp16` 與 `ace_step_1.5_turbo` 準備 3 段短片 + 輕快背景音樂 Prompt）
  - 離線合成全 12 幕自然男聲（總長 4 分 21 秒 / 261.39s）並自動回寫精準每幕秒數、章節條與毫秒字幕到 `episode.json`
- **Next**: 在 Remotion Studio 試看試聽自然男聲與 12 幕節奏；可用 ComfyUI Wan 2.2 生成 3 段 5 秒搞笑短片放入 `clips/` 後執行 `npm run render:ep01` 輸出成片

### [2026-12-01 23:12] — 全面改寫為「開餐廳比喻」輕鬆白話版（連小白都聽得懂）
- **Phase**: Phase 4
- **Status**: Complete（腳本、圖解與 ComfyUI 台詞已全數改版）
- **Done**:
  - 全面將 EP01（`episode.json`、`SCRIPT.md`、`VOICEOVER_FOR_COMFY.txt`）與兩大原理動畫元件（`OomLongjmpDiagram.tsx`、`WorkerUafDiagram.tsx`、`PatchMatrixCard.tsx`）改寫為「開餐廳」白話比喻：流理台爆掉廚師落跑（OOM + `longjmp()`）、服務生沒撕掉 5 號桌舊便條被奧客偷塞假店長指令（Worker UAF）、換新版廚房手冊＋叫老員工下班換班（升版＋重啟 `php-fpm`）
  - 通過 `tsc --noEmit` 編譯檢查
- **Next**: 在 Remotion Studio 預覽改版後的餐廳圖解，並照 `VOICEOVER_FOR_COMFY.txt` 在 ComfyUI 生成語音後執行 `npm run audio:sync`

### [2026-12-01 23:08] — 完成 EP01 全 10 幕旁白自動合成與時間軸對齊
- **Phase**: Phase 4
- **Status**: Complete（本機台灣中文語音已完成串接；Edge TTS 微軟端點目前限流關閉）
- **Done**:
  - 新增 `scripts/generate-voiceover.py`（支援 `macos` / `edge` 引擎、資安技術名詞發音校正、逐句測量真實秒數、自動產出 `audio/S01.mp3`～`S10.mp3` 與整集 `voiceover.mp3` 並回寫 `episode.json`）
  - 更新 `EpisodeVideo.tsx` 與 `types.ts` 支援每幕獨立 `<Audio>`（全集、預覽版、單幕預覽皆有同步聲音）
  - 生成 EP01 完整旁白（230.68s / 3.84 分鐘）並通過 `tsc --noEmit` 檢查
  - 補充 ComfyUI UI 配音工作流檔案：`episodes/ep01-php2shell/VOICEOVER_FOR_COMFY.txt`（10 幕可直接複製貼上的台詞）與 `scripts/sync-audio.py`（`npm run audio:sync` 自動轉檔並依 ComfyUI 音檔真實秒數重算字幕與時間軸）
- **Next**: 在 Remotion Studio 試聽全集節奏；如需升級為更自然的沉穩男聲，可改接本機 ComfyUI 的 `FishAudioTextToSpeech` / `ElevenLabsTextToSpeech`，或安裝本機開源神經網路中文男聲模型
- **Blocker**: Microsoft Edge TTS WebSocket (`speech.platform.bing.com`) 目前回傳 `ConnectionClosedBeforeAudio`（遠端限流）

### [2026-12-01 22:52] — Phase 1～3 全部完成並通過視覺驗收
- **Phase**: Phase 1 / Phase 2 / Phase 3
- **Status**: Complete
- **Done**:
  - 撰寫 EP01（PHP2Shell：`CVE-2026-109618` / `CVE-2026-109619`）完整 5 分鐘逐字口播稿 `episodes/ep01-php2shell/SCRIPT.md` 與 10 幕資料檔 `episodes/ep01-php2shell/episode.json`
  - 建立完整明亮技術簡報風 Remotion 元件庫（`ExplainerLayout`、`SubtitleBar`、`NewsAlertCard`、`KeyMetricsCard`、`OomLongjmpDiagram`、`WorkerUafDiagram`、`ExploitChainCard`、`TerminalShowcase`、`DemoVideoFrame`、`PatchMatrixCard`、`ChecklistCard`、`OutroSummaryCard`）
  - 新增 `scripts/srt-to-captions.mjs`（Whisper `.srt` 轉 Remotion `captions.json`）與 `remotion.config.ts` 自動偵測專案內建 Chrome Headless Shell
  - 通過 `npm run typecheck`（0 errors）並實機渲染 5 張 1080p 關鍵分鏡圖（`S01`、`S03`、`S04`、`S06`、`S07`），經視覺檢查修正 OOM 紅弧長度、UAF Worker 徽章寬度與終端機步進時長後再次驗收通過
- **Next**: 使用者開啟 `npm run studio` 預覽動畫，並依 `SCRIPT.md` 錄製旁白（與選配實作錄屏）後進行 Phase 4 成片輸出
- **Blocker**: 等待使用者錄製 `voiceover.mp3`（與選配 `demo-audit.mp4` / `demo-patch.mp4`）
