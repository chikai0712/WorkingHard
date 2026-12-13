# EP04 企劃藍圖（方案 A）：AI 幫孩子提升學習效率——別再直接問答案！

> **狀態**：已與 CK 確認定案（2026-12-13）  
> **目標受眾**：國小高年級～國中家長與學生（台灣口語、大眾友善、零生硬術語，兼顧想順便練英文聽力的親子與海外觀眾）  
> **音軌與字幕規格**：**中英雙語音軌（中文主音軌＋逐幕時間軸完全對齊之英文獨立配音軌）＋ 100% 中英雙語硬字幕（並同步輸出 `zh-Hant.srt` / `en.srt`）**  
> **目標片長**：8～10 分鐘實機教學長片 ＋ 50–59 秒 9:16 雙語導流 Shorts  
> **製作標準**：嚴格遵守 `.agents/skills/ai-video-production/SKILL.md` 全部 9 大鐵律（M2 Logo、00:00 動態大封面＋固定片頭、反靜態 `focusSteps` 移動紅框與微動畫、100% 中英雙語字幕、防變笨與兒童隱私實機防雷、Gate 1A/1B/2/3A 與關鍵幀抽檢、送審 Google Drive ＋ Telegram）。

---

## 1. 核心科學鉤子與事實查證依據（Gate 1B 必備）

* **核心結論**：用 AI 提升孩子學習效率的關鍵，不是讓 AI「更快給答案」，而是把 AI 變成「**不給答案、只給提示的 24 小時引導式家教**」。
* **研究 1｜華頓商學院（Wharton / UPenn, Bastani et al., *Generative AI Can Harm Learning*）**
  * 實驗規模：近 1,000 名高中生數學長期實測（對照組 vs 一般 ChatGPT `GPT Base` vs 引導護欄版 `GPT Tutor`）。
  * 數據亮點：
    * 直接問普通 AI（`GPT Base`）：練習分數暴漲 **+48%**，但拿掉 AI 考真實測驗時，成績竟比完全沒用 AI 的人**還差 17%**（變成思考拐杖）。
    * 引導式 AI（`GPT Tutor`，不給答案只給提示）：練習分數進步 **+127%**，且拔掉 AI 後考場實力**完全保留、沒有退化**。
* **研究 2｜MIT Media Lab（Kosmyna et al., *Your Brain on ChatGPT: Accumulation of Cognitive Debt*）**
  * 實驗方式：EEG 腦波量測學生寫作時的大腦活躍度（獨立思考 vs 搜尋引擎 vs ChatGPT 代寫）。
  * 數據亮點：直接用 AI 代寫的組別，大腦神經連結活躍度最高下降 **55%**，且 **83%** 的人剛寫完連自己文章的內容都引用不出來（累積「認知負債」）。

---

## 2. YouTube SEO 包裝、中英雙語顯著標註與大廣告海報封面規格

* **第 1 組主標題（自動上架採用，明確標註中英雙語）**：
  `AI 幫孩子讀書別直接問答案！免費 3 招變 24 小時家教｜華頓研究成績反掉 17%【中英雙語音軌＋字幕】`
* **英文在地化標題（供 YouTube Studio 語言／`localizations.en` 使用）**：
  `Don't Let Kids Ask AI for Answers! 3 Free AI Tutor Methods (Wharton -17% Study) | EN/ZH Dual Audio & Subtitles`
* **3 組 A/B 測試備選標題**：
  1. `別讓 AI 把孩子變笨！免費 3 招把 Gemini、ChatGPT、NotebookLM 變專屬家教【中英雙語音軌＋字幕】`
  2. `家長陪讀救星！華頓實測直接問 AI 成績掉 17%，改用這 3 招讓孩子自己學會（中英雙語版｜2026 實機教學）`
  3. `國小國中必看！免費開啟 Gemini、ChatGPT「不給答案模式」＋ NotebookLM 課本庫【中英雙語音軌＋雙語字幕】`
* **大廣告海報封面（`ThumbnailCanvas.tsx`, `variant: 'ad-poster'`）**：
  * 頂部招牌：`⚡ AI 條條通`（含 M2 Logo）
  * 右上紅黃促銷貼紙：`中英雙語🎧`
  * 主標第 1 行：`免費 3 招`（亮藍超大數字＋電光黃粗黑描邊）
  * 主標第 2 行：`AI 變免費家教`（紅底黃框白字大廣告橫幅）
  * 底部副標：`🎧 中英雙語音軌＋字幕・直接問答案掉 17%`
  * 主視覺（3D Pixar 風格）：書桌前開朗思考的國小／國中孩子，身旁漂浮一個拿著發光「提示燈泡卡（非標準答案）」的可愛 AI 小教練。
* **簡介置頂第 1 行＆片內切換提示（必加）**：
  * **簡介第 1 行**：`🎧 本片提供【中／英雙語音軌＋中英雙語字幕】！點擊播放器右下角「⚙ 設定 → 音訊軌（Audio track）」即可自由切換中文或英文配音，陪讀同時練英文聽力！（Switch EN/ZH audio track via ⚙ Settings → Audio track.）`
  * **片內提示角標**：於 `S01` 開場前 6 秒右上角顯示柔和提示膠囊：`🎧 ⚙ 可切換中／英文音軌｜Switch EN/ZH Audio`。
  * **SEO Tags 必含雙語詞**：`中英雙語`, `中英雙語音軌`, `中英字幕`, `Bilingual AI Tutorial`, `AI Tutor for Kids`。

---

## 2B. 中英雙語音軌（Multi-Language Audio）製作與上架規格

> **實務說明**：YouTube Data API v3 至今不支援透過 API 上傳第二條多語音軌（MLA）；因此本集產片會**自動產出完全對齊時間軸的英文配音混音檔**，正片照常透過 Telegram 核准自動上架後，CK 只需到 **YouTube Studio → 語言（Languages）→ 新增英文（English）→ 上傳配音音軌**，約 30 秒即可開啟雙音軌切換！

* **同步產出物（全部對齊相同總秒數與每幕 `startSec`/`endSec`）**：
  1. `out/ep04-ai-kids-study.mp4`：中文主音軌（鎖定 `anchor.wav` 台灣男聲）＋ 100% 中英雙語硬字幕 ＋ BGM／SFX。
  2. `out/ep04-ai-kids-study-en-audio.mp3`（與 `.wav` 備份）：**英文獨立配音軌**（逐幕依各幕英文自然講稿 `en` 合成，以 `ffmpeg` 依每幕精準起訖秒數對齊主片時間軸、超時自動微調語速 `atempo` 確保零溢出，並混入與中文版一致之 BGM Audio Ducking 與轉場 SFX），可直接於 YouTube Studio 上傳為 English Audio Track。
  3. `out/ep04-ai-kids-study-dual-audio.mp4`（可選本機封裝檔）：透過 `ffmpeg` 將中文音軌（`zh-TW`）與英文音軌（`en`）同時封裝進同一支 MP4 供本機／Drive 預覽雙音軌切換。
  4. `episodes/ep04-ai-kids-study/subtitles-zh-Hant.srt` 與 `subtitles-en.srt`：可供 YouTube CC 軟字幕上傳的獨立字幕檔。
  5. `episodes/ep04-ai-kids-study/YOUTUBE_PUBLISH_PACK.md`：除繁中上架包外，另附 **English Title & Description** 區塊，方便於 YouTube Studio 新增英文語言時一鍵貼上。
* **英文配音工具選擇**：
  * 優先以本機 MLX `Qwen3-TTS`（同 `anchor.wav` 聲紋切英文，或實測確認自然度）合成；若英文字正腔圓度或語調不如預期，則自動改用免費高品質英文神經語音（Edge Neural `en-US-AndrewMultilingualNeural` / `en-US-BrianNeural`）並逐幕聽測驗收零破音、零截斷。

---

## 3. 完整 14 幕分鏡結構（對齊 10 分鐘黃金留存架構）

| 幕次 | 元件類型 | 內容重點、實拍與動態設計（嚴禁靜態超過 6–8 秒） |
| :--- | :--- | :--- |
| **S00-COVER** | `cover-billboard` | 2.5 秒動態大廣告海報開場（微縮放、流光掃過、貼紙脈動） |
| **S00** | `channel-intro` | 4.5 秒固定頻道片頭「十分鐘讓你了解最新的 AI」 |
| **S01** | `before-after` | **反直覺痛點冷開場**：左「直接問 AI 抄答案（華頓考場掉 17%、MIT 83% 忘光自己寫什麼）」vs 右「引導式免費家教（練習 +127%、拔掉 AI 實力仍在）」 |
| **S02** | `analogy-stage` | **3D 核心比喻**：AI 不是幫你舉啞鈴的「代寫拐杖」，而是站在旁邊盯動作的「健身教練」——保留大腦必要的「良性困難（Desirable Difficulties）」才會真正長出思考肌肉 |
| **S03** | `tutorial-step` | **第 1 招｜Google NotebookLM 建「零瞎掰」專屬課本庫**：實拍繁中介面（`--mask-pii` 零個資），`focusSteps` 紅框滑移示範上傳自然／社會單元 PDF 或 YouTube 教學片 → 產出心智圖大綱、雙人 Podcast 語音摘要（通勤用聽的預習）＋ 點擊原文出處 Citations 核對防幻覺 |
| **S04** | `tutorial-step` | **第 2 招｜一鍵開啟官方「不給答案模式」**：實拍切換 **Google Gemini「引導式學習 (Guided Learning)」** 與 **ChatGPT「學習模式 (Study Mode)」**，示範國小高年級／國中數學應用題時 AI 如何一次只問一個提示問題 |
| **S05** | `phone-chat` | **實戰對話對比（數學應用題 ＋ 作文陪讀）**：用手機對話氣泡動畫演練「❌ 幫我寫這篇作文／算這題」vs「✅ 孩子先寫 50 字草稿或列到一半的算式，再請 AI 指出邏輯缺口或給修辭方向」 |
| **S06** | `tutorial-step` | **第 3 招｜AI 費曼學習法（角色反轉：換孩子當老師）**：開語音模式讓孩子用白話把自然單元（例如光合作用／浮力）講給 AI 聽，附 **可照抄指令卡 #1（`promptBox`）** 讓 AI 扮「聽不懂的小學生」一直追問盲點，講到 AI 聽懂才過關 |
| **S07** | `tutorial-step` | **第 3 招進階｜AI 智慧錯題本 ＋ 變體刷題**：考卷錯題拍照（先遮姓名）→ 讓 AI 拆解「錯因診斷（觀念不清／計算粗心／讀題陷阱）＋ 核心公式」→ 現場出 3 題改過數字的變體題重寫，3 天／7 天後抽考；附 **可照抄指令卡 #2（`promptBox`）** |
| **S08** | `key-metrics` | **每日 15 分鐘高效學習閉環**：預習 5 分（NotebookLM 聽摘要＋心智圖）→ 卡關解題 5 分（Gemini／ChatGPT 引導模式）→ 輸出檢驗 5 分（費曼口說＋錯題變體題） |
| **S09** | `tutorial-step` | **兒童隱私與防變笨 3 條紅線（實機防雷章節）**：①「先動筆、再開 AI」家庭公約 ② 拍考卷前遮掉姓名／班級／學校 ＋ `focusSteps` 紅框實機示範點擊關閉 ChatGPT／Gemini 的「協助改善 AI 模型」訓練開關（藍變灰 OFF）③ 強制回核課本防 AI 幻覺 |
| **S10** | `myth-vs-fact` | **誠實避坑邊界（AI 做不到的 3 件事）**：① 不能取代孩子親手算題與手寫的手感 ② 幾何圖形／複雜手寫考卷拍照辨識偶爾會出錯，務必人眼核對 ③ 不能取代家長的情緒鼓勵與陪伴 |
| **S11** | `channel-outro` | 固定 4 鍵動態片尾（👍 按讚 → ▶ 訂閱 → ↗ 分享 → 🔔 小鈴鐺＋導流 EP03） |

---

## 4. 3 組家長可直接照抄的繁中指令（放 `promptBox` ＋ YouTube 置頂留言）

1. **蘇格拉底數學／理化引導指令**：
   > 「請扮演耐心的國中／國小家教。接下來我會貼數學題和孩子算到一半的過程，**絕對不要直接給最終答案**，請先指出哪一步觀念卡住，然後一次只問一個簡單問題，引導孩子自己算出下一步。」
2. **AI 費曼學習法（角色反轉）指令**：
   > 「請扮演一個好奇但完全不懂的小學生。我剛讀完『○○單元』，現在換我用白話講給你聽。聽完請針對我講不清楚、跳太快的地方追問我，直到你完全聽懂為止，不要直接給我標準定義。」
3. **智慧錯題本＋變體出題指令**：
   > 「這是我考卷寫錯的題目，請幫我做 3 件事：1) 判斷錯因是觀念不清、粗心還是題目陷阱；2) 用 3 句白話整理核心觀念；3) 幫我出 3 題數字改過、同考點的練習題，等我答完再批改。」

---

## 5. 9:16 豎版雙語導流 Shorts 切角（50–59 秒）

* **選幕鎖定**：`S01`（華頓研究直接問 AI 考試反掉 17% 震撼鉤子）＋ `S04`（一鍵開啟 Gemini 引導式學習／ChatGPT 學習模式，不給答案只給提示），確保總長 `< 60s`。
* **CTA 導流**：導流觀看完整正片拿 3 組家長照抄指令與兒童隱私設定開關。

---

## 6. 實機素材與安全檢核清單

* 實拍零個資繁中介面（`--mask-pii`）：
  1. Google NotebookLM 繁中筆記本（來源區、心智圖／語音摘要、帶引用出處問答）
  2. Google Gemini 繁中「引導式學習 (Guided Learning)」介面
  3. ChatGPT 繁中「學習模式 (Study Mode)」介面
  4. ChatGPT／Gemini「資料控制項 → 關閉協助改善 AI 模型」實機設定畫面
* 3D Pixar 視覺配圖（3–4 張）：封面主視覺、S01/S02「拐杖 vs 健身教練」對比圖、S09 兒童隱私安全護盾圖。
* 全片 100% 繁中＋精簡自然英文雙語字幕（`missing_en == []`），零大陸用語，通過 Gate 1A / 1B / 2 / 3A 與關鍵幀視覺抽檢後送審 Google Drive ＋ Telegram。
