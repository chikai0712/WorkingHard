# Context: Security Knowledge Base

## Project Purpose

A local Markdown-based security knowledge base synchronized to Notion for browsing and sharing.

## Architecture

- Markdown content lives under this directory.
- `scripts/sync-to-notion-v2.py` scans eligible Markdown files and creates/updates Notion pages.
- `.notion-pages.json` stores local file to Notion page mappings.
- `scripts/com.ckchiu.notion-sync.plist` is the source LaunchAgent definition.
- `~/Library/LaunchAgents/com.ckchiu.notion-sync.plist` is the installed LaunchAgent used by macOS `launchd`.

## Current Constraints

- Do not expose or rotate Notion secrets unless explicitly requested.
- Keep changes surgical: fix sync automation only.
- Forbidden zones: do not modify security knowledge-base article content unless the task explicitly asks for content edits.
