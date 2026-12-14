#!/usr/bin/env node
/**
 * Capture real webpage evidence screenshots reliably via Chrome DevTools Protocol.
 *
 * Features:
 *   - Zero npm dependencies (native Node 24 fetch + WebSocket)
 *   - Supports `--profile=.auth/browser-profile` to reuse local logged-in sessions
 *   - Supports `--mask-pii` to automatically blur emails, phone numbers, avatars,
 *     and custom strings listed in `.env.local` (`PII_BLUR_STRINGS`) BEFORE capture
 *   - Supports `--scroll=<px>` and `--wait=<ms>`
 *
 * Usage:
 *   node scripts/capture-evidence.mjs <url> <output-png> [--profile=.auth/browser-profile] [--mask-pii] [--scroll=0]
 */
import fs from 'node:fs';
import path from 'node:path';
import { spawn } from 'node:child_process';

function loadEnvLocal() {
  const envPath = path.resolve(process.cwd(), '.env.local');
  const map = {};
  if (!fs.existsSync(envPath)) return map;
  for (const rawLine of fs.readFileSync(envPath, 'utf-8').split('\n')) {
    const line = rawLine.trim();
    if (!line || line.startsWith('#') || !line.includes('=')) continue;
    const idx = line.indexOf('=');
    const key = line.slice(0, idx).trim();
    const val = line.slice(idx + 1).trim();
    map[key] = val;
  }
  return map;
}

function findChrome(useFullChrome) {
  const localAppData = process.env.LOCALAPPDATA ?? '';
  const systemCandidates = [
    '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',
    'C:\\Program Files\\Google\\Chrome\\Application\\chrome.exe',
    'C:\\Program Files (x86)\\Google\\Chrome\\Application\\chrome.exe',
    localAppData ? path.join(localAppData, 'Google', 'Chrome', 'Application', 'chrome.exe') : '',
    'C:\\Program Files (x86)\\Microsoft\\Edge\\Application\\msedge.exe',
    'C:\\Program Files\\Microsoft\\Edge\\Application\\msedge.exe',
  ].filter(Boolean);
  const systemChrome = systemCandidates.find((p) => fs.existsSync(p));
  if (useFullChrome && systemChrome) return systemChrome;
  const root = path.join(process.cwd(), '.remotion', 'chrome-headless-shell');
  if (fs.existsSync(root)) {
    for (const versionDir of fs.readdirSync(root)) {
      for (const rel of [
        ['mac-arm64', 'chrome-headless-shell-mac-arm64', 'chrome-headless-shell'],
        ['win64', 'chrome-headless-shell-win64', 'chrome-headless-shell.exe'],
      ]) {
        const candidate = path.join(root, versionDir, ...rel);
        if (fs.existsSync(candidate)) return candidate;
      }
    }
  }
  if (systemChrome) return systemChrome;
  throw new Error('No headless Chrome/Edge found.');
}

const args = process.argv.slice(2);
const url = args[0];
const outPath = args[1];
if (!url || !outPath) {
  console.error('Usage: node scripts/capture-evidence.mjs <url> <output-png> [--profile=...] [--mask-pii]');
  process.exit(1);
}

const width = Number(args.find((a) => a.startsWith('--width='))?.split('=')[1] ?? '1440');
const height = Number(args.find((a) => a.startsWith('--height='))?.split('=')[1] ?? '900');
const scrollY = Number(args.find((a) => a.startsWith('--scroll='))?.split('=')[1] ?? '0');
const waitMs = Number(args.find((a) => a.startsWith('--wait='))?.split('=')[1] ?? '4500');
const profileArg = args.find((a) => a.startsWith('--profile='))?.split('=')[1] ?? '';
const maskPii = args.includes('--mask-pii');

const envMap = loadEnvLocal();
const customBlurList = (envMap.PII_BLUR_STRINGS ?? '')
  .split(',')
  .map((s) => s.trim())
  .filter(Boolean);

const port = 9300 + Math.floor(Math.random() * 500);
const absOut = path.resolve(outPath);
fs.mkdirSync(path.dirname(absOut), { recursive: true });

const chromeFlags = [
  '--headless=new',
  '--disable-gpu',
  '--hide-scrollbars',
  '--no-sandbox',
  `--remote-debugging-port=${port}`,
  `--window-size=${width},${height}`,
];
if (profileArg) {
  const absProfile = path.resolve(process.cwd(), profileArg);
  chromeFlags.push(`--user-data-dir=${absProfile}`);
}
chromeFlags.push('about:blank');

const chrome = spawn(findChrome(Boolean(profileArg)), chromeFlags, { stdio: 'ignore' });
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));

async function getWsEndpoint() {
  for (let i = 0; i < 45; i++) {
    try {
      const res = await fetch(`http://127.0.0.1:${port}/json/list`);
      const targets = await res.json();
      const pageTarget = targets.find((t) => t.type === 'page' && t.webSocketDebuggerUrl);
      if (pageTarget) return pageTarget.webSocketDebuggerUrl;
    } catch {
      // retry
    }
    await sleep(200);
  }
  throw new Error('Timed out waiting for Chrome DevTools endpoint.');
}

function sendCdp(ws, id, method, params = {}) {
  return new Promise((resolve, reject) => {
    const timer = setTimeout(() => reject(new Error(`CDP timeout: ${method}`)), 15000);
    const handler = (evt) => {
      const msg = JSON.parse(evt.data.toString());
      if (msg.id === id) {
        clearTimeout(timer);
        ws.removeEventListener('message', handler);
        if (msg.error) reject(new Error(msg.error.message));
        else resolve(msg.result);
      }
    };
    ws.addEventListener('message', handler);
    ws.send(JSON.stringify({ id, method, params }));
  });
}

try {
  const wsUrl = await getWsEndpoint();
  const ws = new WebSocket(wsUrl);
  await new Promise((resolve, reject) => {
    ws.addEventListener('open', resolve, { once: true });
    ws.addEventListener('error', reject, { once: true });
  });

  await sendCdp(ws, 1, 'Emulation.setDeviceMetricsOverride', {
    width,
    height,
    deviceScaleFactor: 2,
    mobile: false,
  });
  await sendCdp(ws, 2, 'Page.enable');
  console.log(`Navigating to ${url} (profile=${profileArg || 'none'}, maskPii=${maskPii}) ...`);
  await sendCdp(ws, 3, 'Page.navigate', { url });
  await sleep(waitMs);

  if (scrollY > 0) {
    await sendCdp(ws, 35, 'Runtime.evaluate', { expression: `window.scrollTo(0, ${scrollY});` });
    await sleep(1200);
  }

  if (maskPii) {
    const maskExpr = `(() => {
      const custom = ${JSON.stringify(customBlurList)};
      const emailRe = /[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\\.[A-Za-z]{2,}/g;
      const phoneRe = /(\\+?886[- ]?|09\\d{2}[- ]?)\\d{3}[- ]?\\d{3}/g;
      const walker = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT);
      const nodes = [];
      let n;
      while ((n = walker.nextNode())) nodes.push(n);
      for (const tn of nodes) {
        const txt = tn.nodeValue || '';
        const hasCustom = custom.some((c) => c && txt.toLowerCase().includes(c.toLowerCase()));
        if (emailRe.test(txt) || phoneRe.test(txt) || hasCustom) {
          if (tn.parentElement) {
            tn.parentElement.style.filter = 'blur(9px)';
            tn.parentElement.style.userSelect = 'none';
          }
        }
      }
      // Also blur common profile avatars in top/bottom nav bars
      document.querySelectorAll('img[alt*="profile" i], img[alt*="avatar" i], [data-testid*="avatar" i]').forEach((el) => {
        el.style.filter = 'blur(8px)';
      });
      return true;
    })()`;
    await sendCdp(ws, 36, 'Runtime.evaluate', { expression: maskExpr });
    await sleep(400);
  }

  const shot = await sendCdp(ws, 4, 'Page.captureScreenshot', { format: 'png' });
  fs.writeFileSync(absOut, Buffer.from(shot.data, 'base64'));
  ws.close();
  console.log(`OK: saved ${absOut} (${fs.statSync(absOut).size} bytes)`);
} finally {
  chrome.kill('SIGKILL');
}
