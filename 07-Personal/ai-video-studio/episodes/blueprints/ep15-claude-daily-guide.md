# EP15 企劃藍圖：Claude 日常必學 6 大用法！30 秒設定、記憶搬家、幫小孩整理考卷到 Gmail 秘書

> **狀態**：CK 核定題目（選項 1）＋加入「幫小孩整理考卷」日常場景，已排入置頂選題並推播至 Telegram，預定於**新 Mac 上線後開工製作**（2026-12-19）  
> **目標集數 ID**：`ep15-claude-daily-guide`  
> **目標受眾**：一般台灣大眾、上班族、家長與 AI 新手（不寫程式也能天天用！前 80% 連免費版就能直接跟著做；繁體中文台灣口語、零大陸用語、零生硬工程術語）。  
> **目標片長**：6 分 30 秒～8 分 30 秒高留存教學長片 ＋ 50–59 秒 9:16 雙語導流 Shorts。  
> **視覺與製作標準**：沿用 `SKILL.md` v2.0 8 段留存骨架（A 類不重複實拍 B-Roll 紀實穿插 ＋ B 類 `MascotOverlay` 圓形吉祥物 ＋ C 類 Remotion 動態圖卡與實機設定動框教學 ＋ 100% 中英雙語字幕 ＋ Gate 0/1A/1B/2/3A 與關鍵幀抽檢，**絕不修改 EP01～EP14 既有檔案**）。  
> **語氣鐵律**：平實自然、好懂實用，嚴禁出現「潑冷水／三盆冷水／先震撼後冷靜／太誇張」等套路或情緒詞。

---

## 1. 開拍前 6 格（Preflight Card，開拍時直接填入 `episode.json`）

- **`product`**：Claude（免費版＋Pro 進階日常功能：全域設定、記憶匯入、Projects、Skills、Google 串接、檔案與簡報生成）
- **`oldPain`**：大家總以為 Claude 是工程師寫程式專用，日常只拿來一問一答，每次還要重複講需求，甚至一不小心就用公司信箱註冊或把免費額度一下燒光
- **`maxNumber`**：30 秒全域設定＋免費就能建 5 個生活專案抽屜＋1 分鐘把 ChatGPT 記憶無痛搬家＋6 個每天用得到的省時情境
- **`demos`**：
  - **`extreme`**：拍一張小孩數學／英文考卷照片丟給 Claude，自動抓出錯題、用白話講解原因，還一鍵生成「舉一反三考前複習卷 PDF」直接印出來練
  - **`daily`**：30 秒設定個人口吻＋從 ChatGPT 一鍵匯入記憶，再串接 Gmail／Google 日曆幫忙掃漏掉的帳單與安排聚餐空檔
  - **`pro`**：把每週重複貼的指令（整理考卷錯題、記帳分類、會議待辦）打包成專屬 Skill，並選擇性搭配雲端排程（`/schedule`）每週自動執行
- **`realCase`**：整合 2026 最新實測功能（Memory Start import 免費開放、免費 5 個 Projects、所有方案可連 Google Gmail／Calendar／Drive、免費可開檔案與簡報設計輸出），並針對「家長整理考卷、上班族掃信箱、旅遊與帳單整理」實作示範
- **`threeLimits`**：
  - **`privacy`**：註冊 Email 無法更改（切勿用公司／學校信箱）；開 Chrome 自動化（預設自動核准）或 Computer Use 前必關網銀與私人分頁；寄信／改行程必先人工確認；只安裝來源可信的 Skill
  - **`barrier`**：深度 Research、Chrome 瀏覽器自動化、雲端排程、Claude Code、Opus／Fable 與 Excel 外掛需要 Pro／Max 付費方案；需要寫實照片仍應使用專門生圖工具
  - **`cost`**：免費版已能用記憶搬家、5 個 Projects、Google 串接與基礎簡報／檔案生成；Pro 付費方案約 USD $20/月起，日常小事建議用 Sonnet＋預設 Effort，避免開高 Effort 一下子把額度用光

---

## 2. YouTube SEO 包裝與大廣告海報封面規格

### 2-1. 標題設計（遵守 Skill §6：工具名 `Claude` 放最前、精簡實用）
1. **主推標題（CK 核定）**：`Claude 日常必學 6 大用法！30 秒設定、記憶搬家、幫小孩整理考卷到 Gmail 秘書`
2. **A/B 備選 B**：`Claude 新手到進階日常教學：免費省額度、整理小孩考卷與自動管信箱技巧`
3. **A/B 備選 C**：`Claude 完整實用教學：註冊避坑、ChatGPT 記憶匯入、5 個生活專案與安全提醒`

### 2-2. 大廣告海報封面規格（`ThumbnailCanvas.tsx`, `variant: 'ad-poster'`）
- **頂部招牌**：`⚡ AI 條條通`（含官方 M2 ∞⚡ Logo）
- **右上促銷貼紙**：`免費也能用!`
- **主標第 1 行**：`Claude 日常6招!`（亮藍大數字 `6`＋電光黃粗黑描邊）
- **主標第 2 行**：`考卷・信箱・簡報!`（紅底黃框白字大廣告橫幅）
- **底部副標**：`🔥 30秒設定・ChatGPT記憶搬家・省額度避坑指南`

### 2-3. 15 組中英雙語 SEO Tags
`Claude教學, Claude日常用法, Claude免費功能, Claude記憶匯入, ChatGPT搬家Claude, Claude Projects, Claude Skills, AI整理考卷, 小孩錯題本AI, Claude Gmail串接, Claude簡報製作, Claude省額度, AI生活應用, Claude Tutorial, AI條條通`

---

## 3. 完整 12 幕分鏡骨架（初級 ➜ 中級 ➜ 進階，全面生活化！）

| 幕次 | 目標秒數 | 元件類型 | 內容重點與日常示範 |
| :--- | :---: | :--- | :--- |
| **S00-COVER** | 2.5s | `cover-billboard` | 2.5 秒大廣告動態海報開場（`Claude 日常6招! / 考卷・信箱・簡報!`） |
| **S01** | 25s | `broll-hook` + `heroOverlay` | **結果式開場（前 3 秒丟數字，零問候）**：大字 `6 招日常神用法 / 80% 免費就能用`。帶出多數人只把 Claude 當聊天機器人太可惜——其實從**幫小孩整理考卷、把 ChatGPT 記憶搬過來、管 Gmail 日曆到一鍵做簡報**，它能包辦你從早到晚的雜事！ |
| **S00** | 4.2s | `channel-intro` | 4.2 秒固定頻道片頭「AI 條條通」（M2 Logo） |
| **S02** | 40s | `tutorial-step` + `focusSteps` | **【初級開局 3 件事：避坑＋30 秒設定＋省額度】**：① **最大避坑**：Claude 註冊 Email **無法更改**，千萬別用公司或學校信箱（換信箱＝對話、記憶、Projects 全消失）② **30 秒全域設定**（`Settings → Instructions for Claude`）：寫好「你是誰＋主要用途＋固定繁體中文條列」③ **省額度秘訣**：日常從 **Sonnet＋預設 Effort** 開始，答案不夠好再升級，別問日常小事也開高 Effort 或 Opus／Fable 把額度燒光！ |
| **S03** | 34s | `tutorial-step` + `focusSteps` | **【日常招 1｜1 分鐘把 ChatGPT 記憶無痛搬進 Claude（免費！）】**：操作 `Settings → Memory → Start import`，把提示詞貼去 ChatGPT 再貼回來，確認開啟 `Generate memory from chats`；並介紹 3 個立刻有感提問習慣（給真實情境＋直接丟照片／PDF 取代打字＋先說「開始前有需要知道的先問我，做完自我檢查」）。 |
| **S04-BUMP** | 1.6s | `micro-bumper` | 黑底大字轉場卡：**「家長與上班族最愛・拍考卷與生活抽屜」** |
| **S04** | 42s | `phone-chat` / `tutorial-step` + 實拍 B-Roll | **【日常招 2｜幫小孩整理考卷＆拍照看懂各種難懂文件（免費！）】**：① **家長神招（重點實演！）**：拿手機拍小孩寫完的數學／英文考卷紅叉錯題丟進 Claude ➜ 自動幫你把錯題分類（粗心 vs 觀念沒懂）、用小學生聽得懂的白話講解，還能開啟檔案生成**直接出一份「舉一反三考前複習卷 PDF」**印出來練！② 同步延伸：拍健檢報告、租屋合約、家電說明書、外文菜單與手寫筆記直接問重點。 |
| **S05** | 38s | `analogy-stage` + `animatedFolders` | **【日常招 3｜Projects 變「5 個生活主題抽屜」（免費最多 5 個！）】**：比喻成 5 個不同抽屜（支援帳號記憶＋專案獨立記憶，也可關掉 `Use account memory` 隔離）——示範一般人最好用的 5 抽屜：**① 小孩錯題與段考複習盒（可同步 Google Drive）② 旅遊規劃室（機票飯店 PDF 排行程）③ 全家健康與冰箱菜單 ④ 租屋／買房／保單比價本 ⑤ 個人履歷與面試室**。 |
| **S06** | 36s | `before-after` + 實拍 B-Roll | **【日常招 4｜把重複雜事打包成 Skills（免寫程式！）】**：一句話分清：**Project 是「放資料的抽屜」，Skill 是「固定做事的食譜」**！只要你**第二次貼上同一段長指令**（例如「每次拍考卷都幫我分錯因＋出 5 題類似題＋轉 PDF」或「每週整理發票記帳表」），開啟 `Code execution and file creation` 就能叫 Claude 直接幫你存成專屬 Skill！（附提醒：只裝來源可信的 Skill） |
| **S07** | 40s | `tutorial-step` + `focusSteps` | **【日常招 5｜串接 Gmail／Google 日曆／雲端＋一鍵做簡報與檔案（免費就能連 Google！）】**：① 點 `+` 連 Google：請 Claude 掃漏看的帳單／快遞信並擬回信草稿、查下週日曆空檔約聚餐、直接讀寫 Drive 文件（執行寄信／改行程前會跳同意確認，務必人工核對！）② **直接產成品**：用 `Output → Design` 或檔案生成，一鍵做旅遊分帳 Excel、精美簡報（匯出 PPT／Google Slides／PDF／Canva）或免寫程式小工具（房貸／分帳計算機）。 |
| **S08** | 34s | `key-metrics` + 實拍 B-Roll | **【日常招 6｜給進階用戶的 3 個省時加分（付費選配）】**：精簡白話帶過不硬塞工程詞——① **Research 深度報告**（點 `+` 搜 5 次以上，1–3 分鐘附來源，網頁版還能順便搜 Gmail／日曆）② **雲端排程 `/schedule`**（筆電關機每週五照跑整理發票或段考複習提醒，講清「何時／找哪／做啥／放哪」四件事）③ **Chrome 側邊欄自動填表比價 & 桌面版 Cowork**。 |
| **S09** | 40s | `cold-water` + 實拍 B-Roll | **【使用前必知的 3 個安全與費用注意事項】**：① **隱私與權限紅線**：Email 註冊後不可改；Chrome 側邊欄預設 `Automatically approve`，使用前**務必關閉網銀與私人分頁**（登入可用 1Password 測試整合）；Computer Use 無沙盒保護、雲端排程權限別亂選 `Skip`；不裝來路不明的 Skill ② **免費 vs 付費門檻**：記憶匯入、5 個 Projects、Google 串接、基礎簡報／檔案免費就有；Research、Chrome 自動化、雲端排程、Claude Code、Opus／Fable 與 Excel 外掛屬付費方案 ③ **額度與生圖限制**：善用 Sonnet 預設 Effort 省額度；真實照片仍建議搭配專門生圖工具。 |
| **S10** | 18s | `channel-outro` | 趨勢收尾＋具體互動提問：**「你最想先用 Claude 解決哪一件日常雜事——幫小孩整理考卷、整理信箱，還是排旅遊行程？留言告訴我，我直接幫你寫好可複製的 Skill 指令！」**＋4 鍵動態片尾。 |

---

## 4. 觀眾可直接照抄的「幫小孩整理考卷」萬用指令（放 `promptBox` ＋ 置頂留言）

```text
這張照片是我小孩剛考完的考卷（請只看畫紅叉或訂正的錯題）。請用繁體中文幫我完成 3 件事：
1. 整理錯題原因：用小學生聽得懂的白話解釋為什麼錯（標註是「粗心」還是「觀念不熟」）。
2. 出 5 題難度一樣的「舉一反三類似練習題」，並把詳解另外放在最下面方便家長對答案。
3. 幫我排版成一份乾淨好列印的 PDF 複習單。
開始之前如果有需要知道的年級或單元範圍，先問我；做完後請自己檢查一次答案是否完全正確！
```

---

## 5. 新電腦開工檢查清單

1. 抓取 **6 段不重複** 1080p Pixabay 實拍紀實 B-Roll（家長陪讀／考卷書桌、筆電整理信箱、旅遊規劃、廚房／日常備忘、資料夾整理、辦公室隱私鎖），每段全集限用一次。
2. 透過 `capture-evidence.mjs --mask-pii` 實拍繁中／英文 Claude 設定頁（`Instructions`、`Memory Start import`、`Projects`、`Connectors`）或高辨識無 PII 示意畫面，嚴禁外洩任何個人帳號資訊。
3. 跑完 **Gate 0 (`preflight`) → MLX 鎖定聲線配音 (`anchor.wav`) → Gate 1A / 2 / 3A → 關鍵幀視覺抽檢 → 雙片渲染（長片＋<60s Shorts）→ `submit-for-review.py` 送審**（絕不自動公開上架）。
