# 📘 AI 條條通 — Facebook 粉專自動串接 ＋ 台灣公開社團安全引流實戰包

> **防限流設計**：我們的自動發布腳本 `scripts/publish/post-facebook.py` 採用 2025–2026 最有效防降觸及架構：
> 1. **主文不放任何外部網址**（自動優先上傳 9:16 雙語 `*-shorts.mp4` 為 **FB Reels**，若無短片則上傳「大廣告海報封面圖」）。
> 2. 發布後自動等待 **45 秒**，再透過 API 將 YouTube 連結貼到 **第一則留言**！

---

## 一、 5 分鐘串通 Facebook 粉專自動發布（沿用你現有的 Meta「AI 條條通」App！）

1. **先確認你有一個 Facebook 粉絲專頁**（例如建立粉專名稱 `AI 條條通`，可用同一個帳號管理）。
2. 打開 [Meta Graph API Explorer](https://developers.facebook.com/tools/explorer/)：
   - 右上角「Meta 應用程式」選擇你已經建好的 **`AI 條條通`**。
   - 「用戶或粉絲專頁」點選 **「取得粉絲專頁存取權杖（Get Page Access Token）」**。
   - 勾選這 2 個權限：
     - `pages_manage_posts`（發布貼文、Reels 與留言）
     - `pages_read_engagement`（讀取粉專資訊）
   - 授權完成後，在下拉選單選你的 **`AI 條條通`** 粉專，複製頂部產生的 **存取權杖（Page Access Token）**。
3. **取得粉專 ID（Page ID）**：在 Graph API Explorer 網址列輸入 `me?fields=id,name` 按「提交」，看到的 `id` 數字就是 `FACEBOOK_PAGE_ID`。
4. **貼入 `.env.local`**：
   ```env
   FACEBOOK_PAGE_ID=你的粉專數字ID
   FACEBOOK_PAGE_ACCESS_TOKEN=你的粉專存取權杖
   FACEBOOK_POST_MODE=auto
   FACEBOOK_COMMENT_DELAY_SEC=45
   ```
5. **驗證並一鍵幫 EP02 發文到臉書粉專**（Windows / Mac 通用指令）：
   ```bash
   # 確認粉專綁定成功
   npm run whoami:facebook

   # 立刻把 EP02（Meta Muse 5 個安全小技巧）的 9:16 Reels + 第一則 YouTube 連結發到粉專！
   npm run publish:facebook:ep02
   ```
   > 之後每次在 Telegram 點 **「✅ 核准公開」**，系統就會自動同時發 **YouTube ＋ Threads ＋ Facebook 粉專（Reels＋延遲留言連結）**！

---

## 二、 為什麼不能「用機器人自動加入臉書社團」？（帳號安全說明）

1. **官方介面已全面關閉**：Meta 已於 2024 年 4 月起永久移除 Facebook Groups API，官方不再開放程式自動搜尋、加入或發文至社團。
2. **外掛自動加社團＝高風險鎖帳號**：任何模擬點擊自動批量加入社團或狂貼網址的腳本，極容易觸發 Facebook 風控驗證、限流（Shadowban）甚至永久停權。
3. **✅ 正確且零封號風險的做法**：由你本人用 3 分鐘點下方精選搜尋連結手動按「加入社團」，再把下方幫你寫好的 **「純乾貨懶人包貼文」**（無硬推銷感、附大封面圖）分享到社團，管理員最容易審核通過、點閱率最高！

---

## 三、 精選台灣活躍公開社團清單（點擊直接進臉書篩選公開社團）

| 類別 | 建議優先搜尋與加入的台灣公開社團方向 | 一鍵開啟臉書社團搜尋 | 最適合分享哪集 |
|---|---|---|---|
| **AI 工具／生成式 AI** | `AIGC 詠唱者交流`、`Generative AI`、`台灣人工智慧應用交流`、`ChatGPT 台灣` | [搜尋：ChatGPT AI 工具 台灣社團](https://www.facebook.com/search/groups/?q=ChatGPT%20AI%20%E5%B7%A5%E5%85%B7%20%E5%8F%B0%E7%81%A3) | **EP02（Meta Muse）**、所有未來 AI 教學 |
| **生成式 AI 實戰** | `生成式 AI 教學`、`AI 職場效率與自動化`、`免費 AI 工具交流` | [搜尋：生成式 AI 教學 社團](https://www.facebook.com/search/groups/?q=%E7%94%9F%E6%88%90%E5%BC%8F%20AI%20%E6%95%99%E5%AD%B8) | **EP02**、每日 AI 選題新片 |
| **WordPress / 架站** | `WordPress Taiwan 社群`、`WordPress 台灣交流` | [搜尋：WordPress Taiwan 社團](https://www.facebook.com/search/groups/?q=WordPress%20Taiwan) | **EP01（PHP2Shell 漏洞自救）** |
| **資安／工程師** | `HITCON`、`資訊安全交流`、`台灣網站管理／Linux 維運` | [搜尋：資安 台灣 社團](https://www.facebook.com/search/groups/?q=%E8%B3%87%E5%AE%89%20%E5%8F%B0%E7%81%A3) | **EP01（PHP2Shell 漏洞自救）** |

> 💡 **加入小技巧**：優先挑選「**公開社團**＋**每日貼文 > 5 篇**＋**成員 > 5,000 人**」且版規允許「分享原創教學影片／整理心得」的社團；先按讚留言互動 1～2 天再發乾貨整理文，觸及率最高！

---

## 四、 現成「社團高過審乾貨貼文」範本（直接複製貼上＋附我們的大廣告封面圖！）

### 📌 給 AI 工具社團（EP02：Meta Muse 5 個防外洩與防盜刷安全技巧）
> **配圖**：附上 `out/ep02-meta-muse-thumbnail.png`（正文不放連結，發出後在第一則留言貼 `https://youtu.be/fIqwgBrZFFI`）

```text
最近很多人都在試 Meta 免費的 AI 代理工具 Muse（可背景查價、整理信箱），
但身邊不少朋友第一次裝就踩到這幾個隱私地雷，幫大家整理出「裝完必鎖的 5 個安全開關」清單，建議直接照著檢查一遍👇

1️⃣ 先關掉「協助改善 AI 模型」：避免你問的私事或工作檔案被拿去當訓練資料
2️⃣ 鎖死瀏覽器「自動填入／上傳／下載」權限：全部改成「一律詢問（Always ask）」
3️⃣ 數位錢包保持空白、絕不綁主力信用卡：只讓 AI 幫你找商品與優惠連結，結帳自己按最安心
4️⃣ 外部串接（如 Gmail）先開「唯讀」：避免 AI 誤刪或誤寄信件
5️⃣ 定期檢查「記憶／身分檔」與「重設 Muse」位置：4 類高危資料（網銀帳密、證件、合約、醫療報告）絕對別上傳

我實際把手機跟電腦畫面錄成一支 10 分鐘手把手教學（附中英雙語字幕，每個開關都有紅框標示位置），
如果有人剛開始用不太確定開關藏在哪裡，我把完整教學影片連結放在第一則留言給大家參考！
```

### 📌 給 WordPress / 資安／網站社團（EP01：PHP2Shell 白話原理＋3 行自檢指令）
> **配圖**：附上 `out/ep01-php2shell-thumbnail.png`（正文不放連結，發出後在第一則留言貼 EP01 的 YouTube 連結）

```text
有在維護 WordPress、電商或 PHP 網站的朋友注意一下！
這波 PHP2Shell（CVE-2026-109618 / 109619，CVSS 9.2）影響範圍非常廣，而且很多團隊「跑完套件更新就以為修好了」，結果漏掉最關鍵的一步還是裸奔中…

幫大家整理成 3 行最快的自檢＋止血指令（不會跑終端機也可以直接截圖給工程師對）：
1️⃣ 查真實 php-fpm 版本（別只看 php -v）：
   php-fpm -v && php -v | head -n 1
2️⃣ 檢查預設常開的危險入口：
   php -i | grep -E 'session.upload_progress.enabled|memory_limit'
3️⃣ 升級完（8.2.35 / 8.3.36 / 8.4.27 / 8.5.12+）務必重啟 php-fpm，並核對所有 Worker PID 與啟動時間全換新！
   （尖峰不能停機可先關掉 session.upload_progress.enabled = Off 並掛 WAF 擋肥大上傳）

為了讓非技術主管也能 3 分鐘聽懂為什麼「沒重啟等於舊員工沒換班」，我做了一支用「開餐廳」比喻的 3 分鐘白話動畫圖解（附中英雙語字幕），影片連結放在第一則留言，有需要自取！
```
