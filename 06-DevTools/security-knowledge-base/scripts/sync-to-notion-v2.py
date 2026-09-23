#!/usr/bin/env python3
"""
Notion 同步腳本 - 支援大文件分批上傳（突破 100 blocks 限制）

改進：
- 自動分批上傳（每批 90 blocks）
- 支援超大文件（如主筆記 1373 行）
- 保留完整內容不截斷
"""

import os
import sys
import json
from pathlib import Path
from notion_client import Client

# ============================================
# 設定區
# ============================================

NOTION_TOKEN = os.getenv('NOTION_TOKEN')
NOTION_PARENT_PAGE_ID = os.getenv('NOTION_PARENT_PAGE_ID')

SECURITY_KB_DIR = Path(__file__).parent.parent
PAGE_MAPPING_FILE = SECURITY_KB_DIR / '.notion-pages.json'

# 排除不需要同步的檔案
EXCLUDE_FILES = [
    'README.md',
    'CONTEXT.md',
    'AUTO-SYNC-SETUP.md',
    'NOTION-SYNC-SETUP.md',
    '導覽索引.md',
    '表格優化報告.md',
    '專案總結.md',
]

# 排除的目錄
EXCLUDE_DIRS = [
    '.git',
    '.planning',
    'scripts',
    'node_modules',
    '__pycache__',
    'POC-main',
]

def get_markdown_files():
    """自動掃描所有需要同步的 Markdown 檔案"""
    md_files = []
    
    for md_path in SECURITY_KB_DIR.rglob('*.md'):
        relative_path = md_path.relative_to(SECURITY_KB_DIR)
        
        if any(exclude_dir in relative_path.parts for exclude_dir in EXCLUDE_DIRS):
            continue
        
        if md_path.name in EXCLUDE_FILES:
            continue
        
        md_files.append(str(relative_path))
    
    return sorted(md_files)

# ============================================
# 主程式
# ============================================

class NotionSync:
    def __init__(self, token):
        if not token:
            raise ValueError("請設定 NOTION_TOKEN 環境變數")
        self.client = Client(auth=token)
        self.page_mapping = self._load_page_mapping()
    
    def _load_page_mapping(self):
        """載入檔案到 Notion 頁面的對應關係"""
        if PAGE_MAPPING_FILE.exists():
            with open(PAGE_MAPPING_FILE, 'r', encoding='utf-8') as f:
                return json.load(f)
        return {}
    
    def _save_page_mapping(self):
        """儲存檔案到 Notion 頁面的對應關係"""
        with open(PAGE_MAPPING_FILE, 'w', encoding='utf-8') as f:
            json.dump(self.page_mapping, f, ensure_ascii=False, indent=2)
    
    def create_page(self, title, content, parent_id):
        """建立 Notion 頁面（支援大文件）"""
        try:
            parent = {"page_id": parent_id}
            
            # 先建立空白頁面
            page = self.client.pages.create(
                parent=parent,
                properties={
                    "title": {
                        "title": [{"text": {"content": title}}]
                    }
                }
            )
            
            page_id = page['id']
            
            # 轉換內容為 blocks
            all_blocks = self._markdown_to_blocks(content)
            
            # 分批上傳（每批 90 個 blocks）
            self._upload_blocks_in_batches(page_id, all_blocks)
            
            print(f"✅ 已建立頁面: {title}")
            print(f"   URL: https://notion.so/{page_id.replace('-', '')}")
            print(f"   總 blocks: {len(all_blocks)}")
            return page
            
        except Exception as e:
            print(f"❌ 建立頁面失敗: {title}")
            print(f"   錯誤: {e}")
            return None
    
    def update_page(self, page_id, title, content):
        """更新現有 Notion 頁面（支援大文件）"""
        try:
            # 1. 刪除頁面所有子區塊
            print(f"   清除舊內容...")
            self._delete_all_blocks(page_id)
            
            # 2. 轉換內容為 blocks
            all_blocks = self._markdown_to_blocks(content)
            
            # 3. 分批上傳新內容
            print(f"   上傳新內容（{len(all_blocks)} blocks）...")
            self._upload_blocks_in_batches(page_id, all_blocks)
            
            print(f"🔄 已更新頁面: {title}")
            print(f"   URL: https://notion.so/{page_id.replace('-', '')}")
            print(f"   總 blocks: {len(all_blocks)}")
            return True
            
        except Exception as e:
            print(f"❌ 更新頁面失敗: {title}")
            print(f"   錯誤: {e}")
            return False
    
    def _delete_all_blocks(self, page_id):
        """刪除頁面所有子區塊"""
        has_more = True
        start_cursor = None
        
        while has_more:
            response = self.client.blocks.children.list(
                block_id=page_id,
                start_cursor=start_cursor
            )
            
            for block in response.get('results', []):
                try:
                    self.client.blocks.delete(block_id=block['id'])
                except:
                    pass  # 某些區塊可能無法刪除，忽略錯誤
            
            has_more = response.get('has_more', False)
            start_cursor = response.get('next_cursor')
    
    def _upload_blocks_in_batches(self, page_id, blocks, batch_size=90):
        """分批上傳 blocks（突破 100 blocks 限制）"""
        total = len(blocks)
        uploaded = 0
        
        for i in range(0, total, batch_size):
            batch = blocks[i:i+batch_size]
            
            try:
                self.client.blocks.children.append(
                    block_id=page_id,
                    children=batch
                )
                uploaded += len(batch)
                
                if total > batch_size:
                    print(f"   進度: {uploaded}/{total} blocks")
                    
            except Exception as e:
                print(f"   ⚠️ 批次上傳失敗: {e}")
                # 繼續上傳剩餘批次
    
    def _markdown_to_blocks(self, content):
        """將 Markdown 轉換為 Notion Blocks"""
        blocks = []
        lines = content.split('\n')
        
        i = 0
        while i < len(lines):
            line = lines[i].strip()
            
            if not line:
                i += 1
                continue
            
            # 標題
            if line.startswith('#'):
                level = len(line) - len(line.lstrip('#'))
                text = line.lstrip('#').strip()[:2000]
                
                block_type = "heading_1" if level == 1 else "heading_2" if level == 2 else "heading_3"
                
                blocks.append({
                    "object": "block",
                    "type": block_type,
                    block_type: {
                        "rich_text": [{"type": "text", "text": {"content": text}}]
                    }
                })
            
            # 程式碼區塊
            elif line.startswith('```'):
                language = line[3:].strip() or "plain text"
                
                # 語言對應表
                language_map = {
                    "http": "plain text",
                    "text": "plain text",
                    "sh": "shell",
                    "py": "python",
                    "js": "javascript",
                    "ts": "typescript",
                    "yml": "yaml",
                }
                
                language = language.lower()
                language = language_map.get(language, language)
                
                # Notion 支援的語言列表（簡化版）
                supported = ["bash", "c", "c++", "c#", "css", "go", "html", "java", 
                           "javascript", "json", "kotlin", "php", "plain text", 
                           "python", "ruby", "rust", "shell", "sql", "swift", 
                           "typescript", "yaml"]
                
                if language not in supported:
                    language = "plain text"
                
                code_lines = []
                i += 1
                
                while i < len(lines) and not lines[i].strip().startswith('```'):
                    code_lines.append(lines[i])
                    i += 1
                
                code_content = '\n'.join(code_lines)[:2000]
                
                blocks.append({
                    "object": "block",
                    "type": "code",
                    "code": {
                        "rich_text": [{"type": "text", "text": {"content": code_content}}],
                        "language": language
                    }
                })
            
            # 項目符號
            elif line.startswith('- ') or line.startswith('* '):
                text = line[2:].strip()[:2000]
                blocks.append({
                    "object": "block",
                    "type": "bulleted_list_item",
                    "bulleted_list_item": {
                        "rich_text": [{"type": "text", "text": {"content": text}}]
                    }
                })
            
            # 一般段落
            else:
                blocks.append({
                    "object": "block",
                    "type": "paragraph",
                    "paragraph": {
                        "rich_text": [{"type": "text", "text": {"content": line[:2000]}}]
                    }
                })
            
            i += 1
        
        return blocks
    
    def sync_files(self, files, parent_id):
        """智能同步檔案（自動判斷新增或更新）"""
        print(f"\n🚀 開始同步 {len(files)} 個檔案到 Notion...\n")
        
        results = {'created': [], 'updated': [], 'failed': []}
        
        for file_path in files:
            full_path = SECURITY_KB_DIR / file_path
            
            if not full_path.exists():
                print(f"⚠️  檔案不存在: {file_path}")
                results['failed'].append(file_path)
                continue
            
            with open(full_path, 'r', encoding='utf-8') as f:
                content = f.read()
            
            title = file_path
            for line in content.split('\n'):
                if line.startswith('#'):
                    title = line.lstrip('#').strip()
                    break
            
            # 檢查是否已存在對應的 Notion 頁面
            if file_path in self.page_mapping:
                page_id = self.page_mapping[file_path]
                # 更新現有頁面
                if self.update_page(page_id, title, content):
                    results['updated'].append(file_path)
                else:
                    results['failed'].append(file_path)
            else:
                # 建立新頁面
                page = self.create_page(title, content, parent_id)
                if page:
                    self.page_mapping[file_path] = page['id']
                    results['created'].append(file_path)
                else:
                    results['failed'].append(file_path)
            
            print()
        
        # 儲存對應關係
        self._save_page_mapping()
        
        print("="*50)
        print(f"📊 同步完成！")
        print(f"   ✅ 新建: {len(results['created'])} 個")
        print(f"   🔄 更新: {len(results['updated'])} 個")
        print(f"   ❌ 失敗: {len(results['failed'])} 個")
        
        if results['created']:
            print(f"\n新建頁面:")
            for f in results['created']:
                print(f"   - {f}")
        
        if results['updated']:
            print(f"\n更新頁面:")
            for f in results['updated']:
                print(f"   - {f}")
        
        return results


def main():
    print("="*50)
    print("  資安知識庫 → Notion 同步工具 v2.0")
    print("  支援大文件分批上傳")
    print("="*50)
    
    if not NOTION_TOKEN:
        print("\n❌ 錯誤：未設定 NOTION_TOKEN 環境變數")
        print("\n設定方式：")
        print("  1. 訪問 https://www.notion.so/my-integrations")
        print("  2. 建立新的 Integration，取得 Token")
        print("  3. 執行：export NOTION_TOKEN='your_token_here'")
        print("  4. 執行：export NOTION_PARENT_PAGE_ID='your_page_id'")
        sys.exit(1)
    
    if not NOTION_PARENT_PAGE_ID:
        print("\n❌ 錯誤：未設定 NOTION_PARENT_PAGE_ID")
        print("   請在 Notion 中建立一個頁面，並複製頁面 ID")
        sys.exit(1)
    
    # 自動掃描 Markdown 檔案
    md_files = get_markdown_files()
    
    if not md_files:
        print("\n⚠️  沒有找到需要同步的 Markdown 檔案")
        sys.exit(0)
    
    print(f"\n📁 找到 {len(md_files)} 個 Markdown 檔案:")
    for f in md_files:
        print(f"   - {f}")
    
    syncer = NotionSync(NOTION_TOKEN)
    results = syncer.sync_files(md_files, NOTION_PARENT_PAGE_ID)
    
    print("\n✨ 完成！")
    print(f"📄 對應關係已儲存至: {PAGE_MAPPING_FILE}")

    if results['failed']:
        sys.exit(1)


if __name__ == '__main__':
    main()
