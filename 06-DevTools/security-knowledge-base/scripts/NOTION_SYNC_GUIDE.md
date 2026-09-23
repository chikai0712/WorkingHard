# Notion 同步設定指南

> 將資安知識庫自動同步到 Notion

## 🚀 快速開始

### 方法 A：手動匯入（最簡單）

1. 開啟 Notion
2. 點擊側邊欄的 `+ New page`
3. 點擊右上角 `...` → `Import` → `Markdown`
4. 選擇所有 `.md` 檔案
5. 完成！

---

### 方法 B：使用 Python 腳本自動同步

## 📋 前置準備

### 1. 安裝 Python 套件

```bash
cd /Users/ckchiu/Desktop/Project/06-DevTools/security-knowledge-base

# 方法 1：使用 pip
pip install notion-client

# 方法 2：使用 requirements.txt
pip install -r scripts/requirements.txt
```

### 2. 取得 Notion API Token

#### 步驟：

1. **訪問 Notion Integrations 頁面**
   ```
   https://www.notion.so/my-integrations
   ```

2. **建立新的 Integration**
   - 點擊 `+ New integration`
   - Name: `Security Knowledge Base Sync`
   - Associated workspace: 選擇你的工作區
   - Type: `Internal`
   - 點擊 `Submit`

3. **複製 Token**
   ```
   會看到類似這樣的 Token：
   secret_xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx
   ```
   ⚠️ 請妥善保管，不要公開分享

4. **設定環境變數**
   
   **macOS / Linux:**
   ```bash
   # 臨時設定（只在當前終端機有效）
   export NOTION_TOKEN="secret_your_token_here"
   
   # 永久設定（加入 ~/.zshrc 或 ~/.bashrc）
   echo 'export NOTION_TOKEN="secret_your_token_here"' >> ~/.zshrc
   source ~/.zshrc
   ```
   
   **Windows:**
   ```cmd
   # 臨時設定
   set NOTION_TOKEN=secret_your_token_here
   
   # 永久設定（使用系統環境變數設定）
   ```

### 3. 取得 Notion 頁面 ID

#### 步驟：

1. **在 Notion 中建立一個父頁面**
   - 名稱：`資安知識庫` 或任意名稱
   - 位置：任何你想放的地方

2. **分享頁面給你的 Integration**
   - 開啟該頁面
   - 點擊右上角 `Share`
   - 點擊 `Invite`
   - 搜尋並選擇你剛建立的 Integration
   - 點擊 `Invite`

3. **複製頁面 ID**
   
   Notion 頁面 URL 格式：
   ```
   https://www.notion.so/My-Page-Title-1234567890abcdef1234567890abcdef
                                          ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
                                          這就是頁面 ID（32 個字元）
   ```
   
   範例：
   ```
   URL: https://www.notion.so/Security-KB-a1b2c3d4e5f6a1b2c3d4e5f6a1b2c3d4
   頁面 ID: a1b2c3d4e5f6a1b2c3d4e5f6a1b2c3d4
   ```

4. **設定環境變數**
   ```bash
   export NOTION_PARENT_PAGE_ID="your_page_id_here"
   ```

---

## ▶️ 執行同步

### 一鍵同步

```bash
cd /Users/ckchiu/Desktop/Project/06-DevTools/security-knowledge-base

# 執行同步腳本
python scripts/sync-to-notion.py
```

### 預期輸出

```
==================================================
  資安知識庫 → Notion 同步工具
==================================================

🚀 開始同步 5 個檔案到 Notion...

✅ 已建立頁面: 資安維運與漏洞總筆記
   URL: https://notion.so/a1b2c3d4...

✅ 已建立頁面: XSS 跨站腳本攻擊實戰指南
   URL: https://notion.so/e5f6a7b8...

✅ 已建立頁面: CSRF 跨站請求偽造實戰指南
   URL: https://notion.so/c9d0e1f2...

✅ 已建立頁面: Burp Suite 實戰使用手冊
   URL: https://notion.so/a3b4c5d6...

✅ 已建立頁面: 真實漏洞案例分析
   URL: https://notion.so/e7f8a9b0...

==================================================
📊 同步完成！
   ✅ 成功: 5 個
   ❌ 失敗: 0 個

✨ 完成！
```

---

## 🔄 自動化同步（進階）

### 設定 Git Hook（每次 commit 自動同步）

```bash
# 建立 post-commit hook
cat > .git/hooks/post-commit << 'EOF'
#!/bin/bash
# 檢查是否有 .md 檔案變更
if git diff-tree --no-commit-id --name-only -r HEAD | grep -q "\.md$"; then
    echo "偵測到 Markdown 檔案變更，開始同步到 Notion..."
    cd /Users/ckchiu/Desktop/Project/06-DevTools/security-knowledge-base
    python scripts/sync-to-notion.py
fi
EOF

# 賦予執行權限
chmod +x .git/hooks/post-commit
```

### 設定 Cron Job（定期自動同步）

```bash
# 編輯 crontab
crontab -e

# 加入以下行（每天晚上 11 點同步）
0 23 * * * cd /Users/ckchiu/Desktop/Project/06-DevTools/security-knowledge-base && python scripts/sync-to-notion.py >> /tmp/notion-sync.log 2>&1
```

---

## 🛠️ 進階設定

### 自訂要同步的檔案

編輯 `scripts/sync-to-notion.py`：

```python
MD_FILES = [
    '資安維運與漏洞總筆記.md',
    'vulnerabilities/XSS-跨站腳本攻擊實戰指南.md',
    # 新增其他檔案...
]
```

### 同步特定檔案

```bash
# 只同步單一檔案
python scripts/sync-to-notion.py --file "資安維運與漏洞總筆記.md"
```

---

## ❓ 常見問題

### Q1: 出現 `notion_client not found`

```bash
# 解決：安裝套件
pip install notion-client
```

### Q2: 出現 `unauthorized` 錯誤

**原因**：
- Token 錯誤或過期
- 未將頁面分享給 Integration

**解決**：
1. 檢查 `NOTION_TOKEN` 是否正確
2. 確認頁面已分享給 Integration

### Q3: 部分格式無法正確顯示

**原因**：Notion API 對 Markdown 的支援有限

**建議**：
- 使用 Notion 手動匯入功能（格式保留較完整）
- 或手動調整 Notion 中的格式

### Q4: 同步後想更新內容怎麼辦？

**方法 1**：刪除舊頁面，重新同步

**方法 2**：使用 Notion API 更新頁面（需修改腳本）

---

## 📚 其他同步方案

### 方案 1：使用 Notion 桌面版拖曳

1. 開啟 Notion 桌面版
2. 直接將 `.md` 檔案拖曳到 Notion 頁面中
3. 完成！

### 方案 2：使用第三方工具

| 工具 | 特色 | 連結 |
|------|------|------|
| **Notion Import** | 官方匯入功能 | 內建於 Notion |
| **Markdown to Notion** | Chrome 擴充功能 | [連結](https://chrome.google.com/webstore) |
| **Notion Enhancer** | 增強功能 | [GitHub](https://github.com/notion-enhancer/notion-enhancer) |

### 方案 3：使用 Obsidian + Notion 雙向同步

如果你使用 Obsidian 管理筆記，可以使用：
- **Obsidian Notion Sync** 插件

---

## 🔐 安全建議

1. **不要將 Token 加入 Git**
   ```bash
   # 確認 .gitignore 包含
   echo ".env" >> .gitignore
   echo "scripts/.env" >> .gitignore
   ```

2. **使用環境變數檔案**
   
   建立 `scripts/.env`：
   ```bash
   NOTION_TOKEN=secret_your_token_here
   NOTION_PARENT_PAGE_ID=your_page_id_here
   ```
   
   修改腳本讀取方式：
   ```python
   from dotenv import load_dotenv
   load_dotenv()
   ```

3. **定期更新 Token**
   - 建議每 3-6 個月更換一次
   - 離職或不再使用時立即撤銷

---

## 📞 需要協助？

遇到問題可以：
1. 查看 [Notion API 文件](https://developers.notion.com/)
2. 檢查腳本輸出的錯誤訊息
3. 在專案中建立 Issue

---

**最後更新**: 2026-07-26  
**維護者**: CK Chiu
