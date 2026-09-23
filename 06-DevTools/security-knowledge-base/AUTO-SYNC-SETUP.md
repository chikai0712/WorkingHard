# 自動同步安裝指南

## 已建立的檔案
✅ `/Users/ckchiu/Desktop/Project/06-DevTools/security-knowledge-base/scripts/auto-sync.sh` - 自動同步腳本
✅ `/Users/ckchiu/Desktop/Project/06-DevTools/security-knowledge-base/scripts/com.ckchiu.notion-sync.plist` - launchd 配置檔案

## 安裝步驟（選擇其中一種方法）

---

### 方法 1：使用 launchd（推薦 - macOS 原生，重啟後仍生效）

```bash
# 1. 確保目錄存在
mkdir -p ~/Library/LaunchAgents

# 2. 複製配置檔案
cp /Users/ckchiu/Desktop/Project/06-DevTools/security-knowledge-base/scripts/com.ckchiu.notion-sync.plist ~/Library/LaunchAgents/

# 3. 載入任務
launchctl load ~/Library/LaunchAgents/com.ckchiu.notion-sync.plist

# 4. 檢查任務是否載入成功
launchctl list | grep notion-sync
```

**如果成功，會顯示：**
```
12345  0  com.ckchiu.notion-sync
```

---

### 方法 2：使用 crontab（簡單，但需要授權）

```bash
# 1. 編輯 crontab
crontab -e

# 2. 在編輯器中加入以下這一行（按 i 進入編輯模式）
0 9 * * * /bin/bash /Users/ckchiu/Desktop/Project/06-DevTools/security-knowledge-base/scripts/auto-sync.sh

# 3. 儲存並退出（按 ESC，然後輸入 :wq）

# 4. 檢查是否設定成功
crontab -l
```

**如果 macOS 要求授權：**
- 系統偏好設定 → 安全性與隱私 → 完整磁碟取用權限
- 勾選 Terminal 或你使用的終端機應用程式

---

### 方法 3：手動設定（最簡單，但需要記得執行）

每天早上 9 點手動執行：

```bash
/Users/ckchiu/Desktop/Project/06-DevTools/security-knowledge-base/scripts/auto-sync.sh
```

或者設定快速指令（macOS Shortcuts）在每天 9:00 執行上述指令。

---

## 測試同步

立即測試一次同步：

```bash
/Users/ckchiu/Desktop/Project/06-DevTools/security-knowledge-base/scripts/auto-sync.sh
```

查看執行日誌：

```bash
cat /tmp/notion-sync.log
```

---

## 管理自動同步任務

### 停止自動同步（launchd）
```bash
launchctl unload ~/Library/LaunchAgents/com.ckchiu.notion-sync.plist
```

### 重新啟動（launchd）
```bash
launchctl load ~/Library/LaunchAgents/com.ckchiu.notion-sync.plist
```

### 停止自動同步（crontab）
```bash
crontab -r  # 刪除所有 cron 任務
```

或編輯 crontab 刪除特定行：
```bash
crontab -e
```

---

## 修改同步時間

### 修改 launchd 時間
編輯 `~/Library/LaunchAgents/com.ckchiu.notion-sync.plist`，修改：
```xml
<key>Hour</key>
<integer>9</integer>    <!-- 改成你想要的小時 (0-23) -->
<key>Minute</key>
<integer>0</integer>    <!-- 改成你想要的分鐘 (0-59) -->
```

然後重新載入：
```bash
launchctl unload ~/Library/LaunchAgents/com.ckchiu.notion-sync.plist
launchctl load ~/Library/LaunchAgents/com.ckchiu.notion-sync.plist
```

### 修改 crontab 時間
編輯 crontab：
```bash
crontab -e
```

修改時間格式：`分 時 日 月 星期`
- 每天 9:00：`0 9 * * *`
- 每天 14:30：`30 14 * * *`
- 每週一 9:00：`0 9 * * 1`

---

## 故障排除

### 查看錯誤日誌
```bash
cat /tmp/notion-sync.log
cat /tmp/notion-sync-stdout.log  # launchd 標準輸出
cat /tmp/notion-sync-stderr.log  # launchd 錯誤輸出
```

### 手動測試腳本
```bash
bash /Users/ckchiu/Desktop/Project/06-DevTools/security-knowledge-base/scripts/auto-sync.sh
```

### Token 過期
編輯 `auto-sync.sh`，更新 `NOTION_TOKEN` 為新的 Token：
```bash
nano /Users/ckchiu/Desktop/Project/06-DevTools/security-knowledge-base/scripts/auto-sync.sh
```

---

## 重要提示

1. **Token 安全**：`auto-sync.sh` 包含敏感的 Notion Token，請勿分享或提交到 Git
2. **日誌清理**：日誌檔案會持續累積，建議定期清理 `/tmp/notion-sync*.log`
3. **電腦需要開機**：launchd 和 cron 都需要電腦在設定的時間開機才會執行

---

**建立時間**：2026-07-26  
**維護者**：CK Chiu
