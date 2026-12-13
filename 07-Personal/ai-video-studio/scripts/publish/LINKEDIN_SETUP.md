# 💼 LinkedIn 自動發文設定（約 10 分鐘，一次性）

發到你的 **LinkedIn 個人頁**。每支影片在 Telegram 審片卡最上面都有一顆
「💼 LinkedIn：這次要發／不發」切換鈕，核准前點一下就能決定這支要不要發。

## 1. 建立 LinkedIn App
1. 打開 https://www.linkedin.com/developers/apps → **Create app**
   - App name：`AI 條條通 Publisher`（自訂）
   - LinkedIn Page：選一個你管理的公司頁（LinkedIn 規定建 App 必須綁一個 Page；只是掛名，不會發到那裡）
2. **Products** 分頁加入兩個免審核產品：
   - `Share on LinkedIn`
   - `Sign In with LinkedIn using OpenID Connect`
3. **Auth** 分頁 → *Authorized redirect URLs* 加入：
   ```
   http://localhost:8765/callback
   ```
4. 同一頁複製 **Client ID** 與 **Primary Client Secret**。

## 2. 填入 `.env.local`
```
LINKEDIN_CLIENT_ID=你的ClientID
LINKEDIN_CLIENT_SECRET=你的ClientSecret
# 新影片的 LinkedIn 開關預設值：off＝預設不發（每支自己點開），on＝預設要發
LINKEDIN_DEFAULT=off
# LinkedIn API 版本（YYYYMM，每個版本至少支援一年；出現 HTTP 426 時改成較新的月份）
LINKEDIN_API_VERSION=202609
```

## 3. 登入一次
```
npm run auth:linkedin
```
瀏覽器會打開 LinkedIn 授權頁 → 按「允許」→ Token、你的帳號 ID 與到期日會自動寫回 `.env.local`。
驗證：`npm run whoami:linkedin`

## 4. 重啟 Telegram 機器人
- Mac：`bash scripts/publish/install-bot-autostart.sh`
- Windows：`npm run win:bot:stop` 再 `npm run win:bot:start`

## ⚠️ 60 天要重新登入一次
LinkedIn 給一般（免審核）App 的 Token 固定 60 天、**沒有自動續期**。
到期前 7 天機器人會在 Telegram 提醒你，屆時在電腦上再跑一次 `npm run auth:linkedin`（約 30 秒）。
`/status` 也會顯示剩幾天。

## 發文內容
- 有 9:16 Shorts 時：上傳原生影片＋專業版文案（不放外部連結以免降低觸及），5 秒後自動在**第一則留言**貼 YouTube 完整版連結。
- 影片上傳失敗時：自動改發 YouTube 連結貼文。
- 想發到**公司專頁**而不是個人頁：需要另外申請 LinkedIn 的 Community Management API（需審核），通過後在 `.env.local` 設 `LINKEDIN_AUTHOR_URN=urn:li:organization:<專頁ID>` 即可。
