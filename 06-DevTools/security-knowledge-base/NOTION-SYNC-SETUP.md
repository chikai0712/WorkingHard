# 📱 Notion 同步設定指引

> 您目前遇到 **403 Forbidden** 錯誤，這表示 Integration 沒有存取權限

---

## 🔧 解決方法（只需 2 分鐘）

### 步驟 1：確認 Integration

1. 訪問 https://www.notion.so/my-integrations
2. 找到您的 Integration（可能叫 "Security Knowledge Base Sync" 或類似名稱）

### 步驟 2：分享頁面給 Integration

1. 開啟 Notion 並找到您的頁面（頁面 ID: `15ce8b22c10981598c0ac30c80bd1f29`）
2. 點擊右上角 **Share** 按鈕
3. 在 **Invite** 輸入框中輸入您的 Integration 名稱
4. 選擇該 Integration 並點擊 **Invite**
5. 確認 Integration 出現在「Connections」列表中

### 步驟 3：重新執行同步

在終端機執行：

```bash
cd /Users/ckchiu/Desktop/Project/06-DevTools/security-knowledge-base

export NOTION_TOKEN='ntn_xxxxxxxxxxxxxxxxxxxx'
export NOTION_PARENT_PAGE_ID='15ce8b22c10981598c0ac30c80bd1f29'

python3 scripts/sync-to-notion.py
```

---

## 📊 本次將同步的新內容

### 新增文件（2個）

1. **OWASP Top 10 2025 深度剖析**
   - 完整 A01-A10 威脅解析
   - SDLC 縱深防禦矩陣
   - 前瞻性資安治理建議

2. **威脅與漏洞對照表**
   - OWASP Top 10 快速對照
   - 已建立漏洞指南清單
   - 待建立漏洞優先級

### 更新文件（3個）

- 資安維運與漏洞總筆記.md（加入 OWASP 連結）
- 導覽索引.md（加入框架章節）
- README.md（更新目錄結構）

---

## 💡 或者使用手動匯入（最簡單）

如果您想快速完成，可以：

1. 開啟 Notion
2. 點擊 `+ New page`
3. 點擊右上角 `...` → `Import` → `Markdown`
4. 選擇以下新檔案：
   - `frameworks/OWASP/OWASP-Top-10-2025-深度剖析.md`
   - `frameworks/OWASP/威脅與漏洞對照表.md`
5. 完成！

---

## 📈 統計數據

知識庫現狀：
- 📁 總文件數：**24 個 Markdown 檔案**
- 🆕 本次新增：**2 個**
- 📝 已同步至 Notion：**15 個**（待更新）
- ⏳ 待同步：**9 個新檔案**

---

**建立時間**：2026-07-27  
**用途**：協助完成 Notion 同步
