# EP06 企劃藍圖：Google Gemini 隱私保護與防盜刷完整設定教學（2026 實機版）

> **系列定位**：AI 資安防護三部曲 #2（EP05 ChatGPT → EP06 Google Gemini → EP07 Claude）  
> **與 EP03 明確區隔**：EP03 主打「Gemini Agent 功能實戰介紹」；本集 EP06 **100% 聚焦個人與 Workspace 隱私設定、2026 最新「獨立關閉模型訓練」、擴充功能斷權、Google 帳戶與付款防盜刷完整鎖死**。  
> **狀態**：規劃完成，待 EP05 完成且 CK 核准後才開工  
> **受眾與語言**：台灣一般大眾、Android 與 Google 帳號用戶（繁體中文＋台灣自然口語、100% 中英雙語字幕）  
> **目標片長**：8～10 分鐘手把手實機教學長片 ＋ 50–59 秒 9:16 雙語 Shorts  
> **製作鐵律**：嚴格遵守 `.agents/skills/ai-video-production/SKILL.md` 全部 9 大原則（新集數 `ep06-gemini-privacy` 嚴格隔離絕不動舊集）。

---

## 1. 2026 實查事實依據（Gate 1B 查證）

* **Google Gemini 市佔第二（~25%–26%，月活近 10 億）**，最大資安特性是**直接綁定你的 Google 主帳號（Gmail、雲端硬碟、日曆、相簿、Chrome 密碼、Google Pay）**，一旦權限與隱私沒管好，波及範圍最廣。
* **Google 官方真實設定路徑與政策（已查證 `support.google.com/gemini`）**：
  1. **2026 重大分離架構**：Google 已將「對話歷史紀錄（History / Gemini 應用程式活動）」與「AI 模型訓練」拆開——現在可以到 `myactivity.google.com/product/gemini`（或 Gemini 設定）**保留側邊欄歷史紀錄，同時單獨關閉 AI 模型訓練**。
  2. **自動刪除控制**：可針對 Gemini 活動紀錄設定 **3 個月／18 個月／36 個月** 自動清除，或手動刪除單筆／全部紀錄。
  3. **關閉紀錄後的安全留存窗口**：即使關閉歷史紀錄，Google 仍會為安全與除錯暫存對話一段時間（最長約 2 個月／依最新政策），但**不會用於生成式 AI 模型訓練**。
  4. **👍／👎 回饋破功陷阱**：只要對回答按讚／倒讚並送出意見回饋，該段對話與附件仍可能送交人工審查員檢視，繞過原本的退出設定！
  5. **擴充功能（Extensions）逐項管理**：Gemini 不會在背景亂掃整個 Gmail／Drive，只有在開啟擴充功能且呼叫 `@Gmail`／`@Drive` 或相關指令時才讀取；可於 `Gemini 設定 → 擴充功能` 逐項關閉不需要的串接。
  6. **個人帳號 vs Google Workspace**：企業／教育版 Workspace 預設不拿你的內容訓練外部模型，並由管理員統一控管。
  7. **Google 帳號連動防盜刷**：除 Gemini 本身，更要檢查 `myaccount.google.com` 的 **兩步驟驗證／Passkey**、**第三方應用程式存取權**、以及 **Chrome／Google Pay 自動填入付款方式**。

---

## 2. YouTube SEO 包裝與大廣告海報封面草案

* **主標題草案**：
  `Google Gemini 必關的 6 個隱私與防盜刷設定！綁 Gmail、雲端硬碟最怕外洩，2026 最新「單獨關訓練」實機教學`
* **3 組 A/B 備選標題**：
  1. `用 Gemini 一定要檢查！2026 終於能保留紀錄又關訓練？6 招鎖死 Gmail、Drive 與 Google Pay 防盜刷`
  2. `你的 Google 帳號最危險！Gemini 隱私設定完整教學：關訓練、設自動刪除、鎖擴充功能與防亂刷卡`
  3. `按讚竟會送人工看？Google Gemini 6 大隱私地雷與防盜刷鎖定教學（2026 繁中實機步驟）`
* **大廣告海報封面（`ad-poster`）**：
  * 右上紅黃貼紙：`Gemini必鎖!`
  * 主標第 1 行：`必關 6 開關`（超大亮藍字＋電光黃描邊）
  * 主標第 2 行：`Gemini護住Gmail與刷卡`（紅底黃框白字大橫幅）
  * 底部副標：`單獨關訓練・3個月自動刪・鎖擴充與付款`

---

## 3. 完整 13 幕分鏡結構

| 幕次 | 元件類型 | 內容重點、實機截圖與動態設計 |
| :--- | :--- | :--- |
| **S00-COVER** | `cover-billboard` | 2.5 秒動態大廣告海報開場（含 M2 Logo） |
| **S00** | `channel-intro` | 4.5 秒固定頻道片頭「十分鐘讓你了解最新的 AI」 |
| **S01** | `before-after` | **痛點冷開場**：左「Google 帳號裸奔用 Gemini（Gmail、雲端、相簿、付款全綁一起，開著訓練又沒鎖擴充）」vs 右「10 分鐘鎖死 6 道防線（保留紀錄又能關訓練、斷開不用串接、守住 Google Pay）」 |
| **S02** | `analogy-stage` | **3D 核心比喻**：Google 帳號像「整棟大樓的總門禁卡」，Gemini 則是新來的數位管家——一定要分層發門禁，不能把保險箱和書房鑰匙全掛同一串 |
| **S03** | `tutorial-step` | **設定 #1｜獨立關閉「AI 模型訓練」（2026 新架構）**：實機截圖 `myactivity.google.com/product/gemini` → `focusSteps` 紅框示範保留對話歷史同時關閉「AI 模型訓練」開關 |
| **S04** | `tutorial-step` | **設定 #2｜設定「3 個月自動刪除」＋清理舊紀錄**：實機截圖 Gemini 活動頁自動刪除選單 → 紅框示範改為 3 個月自動清除，並說明關閉紀錄後仍有暫存安全窗口（不訓練） |
| **S05** | `tutorial-step` | **設定 #3｜避開「按 👍／👎 送人工審查」隱藏陷阱**：實機畫面標示回答下方的讚／倒讚按鈕（打紅叉警示）→ 提醒含個資或工作內容的對話絕不按回饋 |
| **S06** | `tutorial-step` | **設定 #4｜逐項關閉不用的「擴充功能（Extensions）」**：實機截圖 `Gemini 設定 → 擴充功能` → 紅框示範關閉不需要的 Google Workspace（`@Gmail`、`@Drive`、`@文件`）與其他串接，釐清「不會偷掃但不用就關」原則 |
| **S07** | `tutorial-step` | **設定 #5｜鎖死 Google 總帳號安全與第三方授權**：實機截圖 `myaccount.google.com/security` → 開啟兩步驟驗證／Passkey、檢視裝置登入、撤銷可疑第三方 App 存取權 |
| **S08** | `tutorial-step` | **設定 #6｜防亂用個資與防盜刷 4 條鐵律（Google Pay／Chrome 聯防）**：① 關閉 Chrome／瀏覽器「自動填入付款方式與密碼」防 AI 代理誤觸 ② 檢查 Google Pay 綁卡，訂閱 AI 改用低額度副卡／虛擬卡 ③ 購物比價只看連結、結帳親手回官網 ④ 絕不在 Gemini 貼銀行帳密、卡號與證件 |
| **S09** | `key-metrics` | **個人 Google 帳號 vs 公司／學校 Workspace 隱私差異表**：一圖看懂兩者在模型訓練、人工審查與資料保留上的差異 |
| **S10** | `myth-vs-fact` | **4 類禁區資料 ＋ 3 大 Gemini 迷思破解**：（「關掉紀錄是不是側邊欄全不見？」、「Gemini 會自動偷看我整封 Gmail 嗎？」、「按個倒讚抱怨沒關係吧？」） |
| **S11** | `phone-chat` | **實戰安全問法對比**：手機對話示範如何安全用 Gemini 整理信件／行程草稿而不暴露客戶隱私與付款資訊 |
| **S12** | `channel-outro` | 固定 4 鍵動態片尾（導流 EP05 ChatGPT 與預告下一集 EP07 Claude 隱私設定） |

---

## 4. 9:16 雙語導流 Shorts 切角（50–59 秒）

* **選幕**：`S01`（Google 帳號全綁一起的痛點）＋ `S03`（30 秒示範 2026 新設定「保留紀錄又能獨立關閉模型訓練」），導流看完整 6 大設定與 Google Pay 防盜刷。

---

## 5. 設定截圖盤點與取得方式（待 CK 核准確認）

* **現有可複用／參考之官方繁中截圖（位於 `public/episodes/ep03-gemini-agent/real-ui/`）**：
  * `gemini-privacy-zh.png`（Google 官方 Gemini 隱私權中心繁中頁）
  * `gemini-activity-guide-zh.png`（Google 官方 Gemini 活動說明繁中頁）
  * `gemini-workspace-ext-zh.png`（官方 Workspace 擴充功能說明繁中頁）
  * `gemini-home-zh.png`（Gemini 繁中首頁）
* **官網缺少、建議登入實拍（`--mask-pii` 零個資）補齊的 4 張真實設定開關截圖**：
  1. `gemini-myactivity-toggles.png`：`myactivity.google.com/product/gemini` 實機「模型訓練開關＋自動刪除」頁
  2. `gemini-extensions-live.png`：`gemini.google.com` 內 `設定 → 擴充功能` 真實開關清單
  3. `google-account-security.png`：`myaccount.google.com/security` 兩步驟驗證／第三方存取權頁
  4. `chrome-payment-autofill.png`：Chrome `設定 → 自動填入和密碼 → 付款方式` 關閉開關頁
* **取得方式（請 CK 確認）**：核准到 EP06 時，以上述 4 張現有官方繁中頁＋本機 `--mask-pii` 實拍補齊這 4 張真實開關頁（或由 CK 提供去個資截圖）。
