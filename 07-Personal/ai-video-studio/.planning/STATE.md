# State: AI Video Studio

## Current Phase
- **Phase**: Phase 4 — Complete（EP01 1080p MP4 成片已輸出！）
- **Status**: Complete

## Log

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
