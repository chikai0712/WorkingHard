# Notion 同步快速參考卡

## 🚀 三種方法比較

| 方法 | 難度 | 時間 | 自動化 | 推薦度 |
|------|------|------|--------|--------|
| **手動匯入** | ⭐ | 5 分鐘 | ❌ | ⭐⭐⭐⭐⭐ |
| **Python 腳本** | ⭐⭐⭐ | 15 分鐘 | ✅ | ⭐⭐⭐⭐ |
| **拖曳上傳** | ⭐ | 2 分鐘 | ❌ | ⭐⭐⭐ |

---

## 方法 1：手動匯入（推薦新手）

### 步驟

```
1. 開啟 Notion
2. 右上角 ... → Import → Markdown
3. 選擇所有 .md 檔案
4. 完成！
```

### 優點
- ✅ 最簡單，無需設定
- ✅ 格式保留最完整
- ✅ 支援批次匯入

### 缺點
- ❌ 需手動操作
- ❌ 更新時要重新匯入

---

## 方法 2：Python 自動同步（推薦開發者）

### 一鍵啟動

```bash
# 設定環境變數（只需一次）
export NOTION_TOKEN="secret_xxx"
export NOTION_PARENT_PAGE_ID="xxx"

# 執行同步
./scripts/notion-sync.sh
```

### 完整步驟

#### 1. 取得 Notion Token

```
訪問：https://www.notion.so/my-integrations
→ 建立 Integration
→ 複製 Token
```

#### 2. 取得頁面 ID

```
Notion URL: 
https://www.notion.so/My-Page-abc123def456abc123def456abc123de
                                ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
                                這是頁面 ID（32 字元）
```

#### 3. 分享頁面給 Integration

```
開啟 Notion 頁面
→ 右上角 Share
→ Invite 你的 Integration
```

#### 4. 執行同步

```bash
cd /Users/ckchiu/Desktop/Project/06-DevTools/security-knowledge-base

# 安裝依賴
pip install -r scripts/requirements.txt

# 執行同步
python scripts/sync-to-notion.py
```

### 自動化選項

#### 每次 Git Commit 自動同步

```bash
# 建立 Git Hook
cat > .git/hooks/post-commit << 'EOF'
#!/bin/bash
if git diff-tree --no-commit-id --name-only -r HEAD | grep -q "\.md$"; then
    python scripts/sync-to-notion.py
fi
EOF

chmod +x .git/hooks/post-commit
```

#### 定時自動同步（每天 23:00）

```bash
# 編輯 crontab
crontab -e

# 加入
0 23 * * * cd /path/to/security-knowledge-base && python scripts/sync-to-notion.py
```

---

## 方法 3：拖曳上傳

### 步驟

```
1. 開啟 Notion 桌面版
2. 將 .md 檔案直接拖曳到 Notion 頁面
3. 完成！
```

---

## 🔧 常見問題速查

### Q: Token 在哪裡找？
```
https://www.notion.so/my-integrations
```

### Q: 頁面 ID 在哪裡？
```
URL 最後的 32 個字元
https://notion.so/Page-abc123def456abc123def456abc123de
                      ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
```

### Q: 出現 unauthorized 錯誤？
```
1. 檢查 Token 是否正確
2. 確認頁面已分享給 Integration
```

### Q: 想同步特定檔案？
```python
# 編輯 scripts/sync-to-notion.py
MD_FILES = [
    '資安維運與漏洞總筆記.md',
    # 註解掉不需要的檔案
]
```

---

## 📂 檔案清單

同步的檔案：

```
✅ 資安維運與漏洞總筆記.md (主筆記)
✅ vulnerabilities/XSS-跨站腳本攻擊實戰指南.md
✅ vulnerabilities/CSRF-跨站請求偽造實戰指南.md
✅ tools/Burp-Suite-實戰使用手冊.md
✅ case-studies/真實漏洞案例分析.md
```

---

## 💡 推薦工作流程

### 日常使用

```
1. 在本地編輯 Markdown 檔案
2. Git commit
3. 自動同步到 Notion（如已設定 Hook）
```

### 首次設定

```
1. 使用「方法 1：手動匯入」快速上傳
2. 後續更新再考慮自動化
```

---

## 📚 延伸閱讀

- [完整設定指南](NOTION_SYNC_GUIDE.md)
- [Notion API 文件](https://developers.notion.com/)
- [Python 腳本源碼](sync-to-notion.py)

---

**最後更新**: 2026-07-26  
**需要協助**: 參考 [NOTION_SYNC_GUIDE.md](NOTION_SYNC_GUIDE.md)
