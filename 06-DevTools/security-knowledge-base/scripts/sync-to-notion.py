#!/usr/bin/env python3
"""
Notion 同步腳本 - 智能同步 Markdown 到 Notion（支援增量更新）

使用方式：
1. 安裝套件：pip install notion-client
2. 取得 Notion API Token：https://www.notion.so/my-integrations
3. 設定環境變數：export NOTION_TOKEN="your_token"
4. 執行：python sync-to-notion.py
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
    'AUTO-SYNC-SETUP.md',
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
]

def get_markdown_files():
    """自動掃描所有需要同步的 Markdown 檔案"""
    md_files = []
    
    for md_path in SECURITY_KB_DIR.rglob('*.md'):
        # 轉換為相對路徑
        relative_path = md_path.relative_to(SECURITY_KB_DIR)
        
        # 檢查是否在排除目錄中
        if any(exclude_dir in relative_path.parts for exclude_dir in EXCLUDE_DIRS):
            continue
        
        # 檢查是否在排除檔案中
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
        """建立 Notion 頁面"""
        try:
            parent = {"page_id": parent_id}
            
            page = self.client.pages.create(
                parent=parent,
                properties={
                    "title": {
                        "title": [{"text": {"content": title}}]
                    }
                },
                children=self._markdown_to_blocks(content)
            )
            
            print(f"✅ 已建立頁面: {title}")
            print(f"   URL: https://notion.so/{page['id'].replace('-', '')}")
            return page
            
        except Exception as e:
            print(f"❌ 建立頁面失敗: {title}")
            print(f"   錯誤: {e}")
            return None
    
    def update_page(self, page_id, title, content):
        """更新現有 Notion 頁面"""
        try:
            # 1. 刪除頁面所有子區塊
            blocks = self.client.blocks.children.list(block_id=page_id)
            for block in blocks.get('results', []):
                try:
                    self.client.blocks.delete(block_id=block['id'])
                except:
                    pass  # 某些區塊可能無法刪除，忽略錯誤
            
            # 2. 新增新內容
            new_blocks = self._markdown_to_blocks(content)
            self.client.blocks.children.append(block_id=page_id, children=new_blocks)
            
            print(f"🔄 已更新頁面: {title}")
            print(f"   URL: https://notion.so/{page_id.replace('-', '')}")
            return True
            
        except Exception as e:
            print(f"❌ 更新頁面失敗: {title}")
            print(f"   錯誤: {e}")
            return False
    
    def _markdown_to_blocks(self, content):
        """將 Markdown 轉換為 Notion Blocks"""
        blocks = []
        lines = content.split('\n')
        
        i = 0
        while i < len(lines) and len(blocks) < 100:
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
                
                # 支援的語言列表（Notion API 限制）
                supported_languages = {
                    "abap", "abc", "agda", "arduino", "ascii art", "assembly", "bash", "basic",
                    "bnf", "c", "c#", "c++", "clojure", "coffeescript", "coq", "css", "dart",
                    "dhall", "diff", "docker", "ebnf", "elixir", "elm", "erlang", "f#", "flow",
                    "fortran", "gherkin", "glsl", "go", "graphql", "groovy", "haskell", "hcl",
                    "html", "idris", "java", "javascript", "json", "julia", "kotlin", "latex",
                    "less", "lisp", "livescript", "llvm ir", "lua", "makefile", "markdown",
                    "markup", "matlab", "mathematica", "mermaid", "nix", "notion formula",
                    "objective-c", "ocaml", "pascal", "perl", "php", "plain text", "powershell",
                    "prolog", "protobuf", "purescript", "python", "r", "racket", "reason",
                    "ruby", "rust", "sass", "scala", "scheme", "scss", "shell", "smalltalk",
                    "solidity", "sql", "swift", "toml", "typescript", "vb.net", "verilog",
                    "vhdl", "visual basic", "webassembly", "xml", "yaml"
                }
                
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
                
                # 正規化語言標籤
                language = language.lower()
                language = language_map.get(language, language)
                
                # 如果不支援，用 plain text
                if language not in supported_languages:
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
    print("  資安知識庫 → Notion 同步工具")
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
    syncer.sync_files(md_files, NOTION_PARENT_PAGE_ID)
    
    print("\n✨ 完成！")
    print(f"📄 對應關係已儲存至: {PAGE_MAPPING_FILE}")


if __name__ == '__main__':
    main()
