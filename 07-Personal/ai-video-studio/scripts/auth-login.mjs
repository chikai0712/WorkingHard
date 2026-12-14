#!/usr/bin/env node
/**
 * One-time interactive browser login helper (ZERO plaintext passwords stored!).
 *
 * Launches your local Chrome with an isolated, gitignored profile directory
 * (`.auth/browser-profile`). You log in once (including 2FA / passkey), close
 * the window, and future `capture-evidence.mjs --profile=.auth/browser-profile --mask-pii`
 * runs reuse that encrypted browser session automatically while blurring PII.
 *
 * Usage:
 *   node scripts/auth-login.mjs [url]
 *   npm run auth:muse
 */
import fs from 'node:fs';
import path from 'node:path';
import { spawnSync } from 'node:child_process';

const targetUrl = process.argv[2] ?? 'https://muse.ai';
const profileDir = path.resolve(process.cwd(), '.auth', 'browser-profile');
fs.mkdirSync(profileDir, { recursive: true });

const localAppData = process.env.LOCALAPPDATA ?? '';
const chromeCandidates = [
  '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',
  '/Applications/Brave Browser.app/Contents/MacOS/Brave Browser',
  '/Applications/Chromium.app/Contents/MacOS/Chromium',
  'C:\\Program Files\\Google\\Chrome\\Application\\chrome.exe',
  'C:\\Program Files (x86)\\Google\\Chrome\\Application\\chrome.exe',
  localAppData ? path.join(localAppData, 'Google', 'Chrome', 'Application', 'chrome.exe') : '',
  'C:\\Program Files (x86)\\Microsoft\\Edge\\Application\\msedge.exe',
  'C:\\Program Files\\Microsoft\\Edge\\Application\\msedge.exe',
].filter(Boolean);

const chromeBin = chromeCandidates.find((p) => fs.existsSync(p));
if (!chromeBin) {
  console.error('❌ 找不到本機 Chrome / Edge 瀏覽器，請確認已安裝 Google Chrome。');
  process.exit(1);
}

console.log('===============================================================');
console.log('🔐 安全登入模式（不儲存任何明文密碼，Cookie 僅存本機 .auth/）');
console.log(`🌐 目標網站：${targetUrl}`);
console.log(`📁 Profile ：${profileDir}`);
console.log('👉 請在跳出的瀏覽器完成登入，確認進入主畫面後直接關閉視窗即可！');
console.log('===============================================================');

spawnSync(
  chromeBin,
  [
    `--user-data-dir=${profileDir}`,
    '--no-first-run',
    '--no-default-browser-check',
    '--window-size=1440,900',
    targetUrl,
  ],
  { stdio: 'inherit' }
);

console.log('✅ 瀏覽器已關閉，登入階段已安全保存在本機 .auth/browser-profile（已被 .gitignore 排除）。');
