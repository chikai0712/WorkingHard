# AI Video Studio（Remotion 程式化影片工作坊）

專為 **5 分鐘 AI／資安即時快訊 + 原理動畫 + 實作排查 + 維運經驗** 打造的 Video-as-Code 模板專案。
採用**簡潔明亮技術簡報風（Light / Technical Explainer）**與**資料驅動（`episode.json`）**架構，改一幕秒數時後續時間軸自動順延，不會錯位。

---

## 目錄結構

```text
ai-video-studio/
├── episodes/
│   └── ep01-php2shell/
│       ├── SCRIPT.md          # 完整 5 分鐘逐字口播稿、分鏡表與錄屏清單
│       └── episode.json       # 全集資料檔（10 幕時間軸、文字、CVE、字幕）
├── public/
│   └── episodes/
│       └── ep01-php2shell/    # 放你自錄的 voiceover.mp3、demo-*.mp4、captions.json
├── scripts/
│   └── srt-to-captions.mjs    # Whisper .srt 轉 Remotion captions.json 工具
└── src/
    ├── Root.tsx               # 全集 (5:00) + 預覽版 + 單幕獨立預覽 Compositions
    ├── EpisodeVideo.tsx       # 時間軸組裝引擎（自動串接 Sequence、音軌、字幕）
    ├── theme.ts               # 明亮簡報風色彩、字體與陰影設計規範
    └── components/            # 9 大可重複使用動畫元件庫
```

---

## 快速開始

### 1. 開啟 Remotion Studio 即時預覽與微調

```bash
npm run studio
```

開啟瀏覽器後，左側會看到：
- `EP01-PHP2Shell-Full`：完整 5 分鐘（10 幕、9000 frames @ 30fps）
- `EP01-PHP2Shell-Preview`：快訊開場 + OOM 原理圖快速預覽
- `EP01-S01-*` ～ `EP01-S10-*`：每一幕獨立預覽，方便單獨微調動畫與文字

### 2. 匯入你自錄的旁白、Whisper 字幕與實作錄影

1. 照 [SCRIPT.md](episodes/ep01-php2shell/SCRIPT.md) 錄好旁白音檔，存到：
   `public/episodes/ep01-php2shell/voiceover.mp3`
2. 用 Whisper 產生 `voiceover.srt`，執行轉換腳本：
   ```bash
   node scripts/srt-to-captions.mjs \
     public/episodes/ep01-php2shell/voiceover.srt \
     public/episodes/ep01-php2shell/captions.json
   ```
3. （選配）若要將 S06 / S08 的終端機動畫換成你的真實螢幕錄影，將錄好的 MP4 放到：
   - `public/episodes/ep01-php2shell/demo-audit.mp4`
   - `public/episodes/ep01-php2shell/demo-patch.mp4`
4. 打開 `episodes/ep01-php2shell/episode.json` 填入路徑並依實際錄音調整每幕 `durationSec`：
   ```json
   "audioPath": "episodes/ep01-php2shell/voiceover.mp3",
   "captionsPath": "episodes/ep01-php2shell/captions.json"
   ```
   並在 S06 / S08 的 `data.videoPath` 填入對應 MP4 路徑即可自動切換成 `<OffthreadVideo>` 混剪模式（未填時自動呈現動畫終端機）。

### 3. 輸出正式 1080p MP4

```bash
# 輸出完整 5 分鐘成片
npm run render:ep01

# 只渲染快速預覽片段
npm run render:ep01:preview
```

---

## 下一集（EP02+）怎麼快速量產？

只需要複製 `episodes/ep01-php2shell/` 成 `episodes/ep02-<topic>/`，修改 `episode.json` 內容並在 `src/Root.tsx` 註冊一組新 `<Composition>`，整套明亮簡報風外框、章節條、CVE 快訊卡、終端機演示、修補矩陣與動態字幕都能直接重複套用。
