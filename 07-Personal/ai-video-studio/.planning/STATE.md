# State: AI Video Studio

## Current Phase
- **Phase**: Phase 4 — 畫面／腳本／元件庫皆已完成，待明天定案台灣新聞男主播聲線並輸出成片
- **Status**: Paused for today (Synced to GitHub)

## Log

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
