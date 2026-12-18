#!/usr/bin/env node
/**
 * Real-UI screenshot tour for EP13 (Muse Video 2 step-by-step generation walkthrough).
 * Reuses the same read-only CDP capture pattern as capture-muse-tour.mjs.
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
    map[line.slice(0, idx).trim()] = line.slice(idx + 1).trim();
  }
  return map;
}

const envMap = loadEnvLocal();
const customBlurList = (envMap.PII_BLUR_STRINGS ?? '')
  .split(',')
  .map((s) => s.trim())
  .filter(Boolean);

const profileDir = path.resolve(process.cwd(), '.auth', 'browser-profile');
const outDir = path.resolve(process.cwd(), 'public', 'episodes', 'ep13-muse-video2-walkthrough', 'real-ui');
fs.mkdirSync(outDir, { recursive: true });

for (const f of ['SingletonLock', 'SingletonSocket', 'SingletonCookie']) {
  const p = path.join(profileDir, f);
  try { if (fs.existsSync(p)) fs.unlinkSync(p); } catch {}
}

function findChromeBin() {
  const candidates = [
    '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',
    '/usr/bin/google-chrome',
    '/usr/bin/chromium',
  ];
  for (const c of candidates) if (c && fs.existsSync(c)) return c;
  throw new Error('找不到 Chrome/Edge 瀏覽器！');
}

const port = 9650 + Math.floor(Math.random() * 200);
const chromeBin = findChromeBin();
const chrome = spawn(
  chromeBin,
  [
    '--headless=new',
    '--disable-gpu',
    '--hide-scrollbars',
    '--no-sandbox',
    `--remote-debugging-port=${port}`,
    '--window-size=1440,900',
    `--user-data-dir=${profileDir}`,
    'about:blank',
  ],
  { stdio: 'ignore' }
);

const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
let msgId = 1;

async function getWsEndpoint() {
  for (let i = 0; i < 45; i++) {
    try {
      const res = await fetch(`http://127.0.0.1:${port}/json/list`);
      const targets = await res.json();
      const pageTarget = targets.find((t) => t.type === 'page' && t.webSocketDebuggerUrl);
      if (pageTarget) return pageTarget.webSocketDebuggerUrl;
    } catch {}
    await sleep(200);
  }
  throw new Error('Timed out waiting for Chrome DevTools endpoint.');
}

function sendCdp(ws, method, params = {}) {
  const id = msgId++;
  return new Promise((resolve, reject) => {
    const timer = setTimeout(() => reject(new Error(`CDP timeout: ${method}`)), 20000);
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

async function evalJs(ws, expression) {
  const res = await sendCdp(ws, 'Runtime.evaluate', { expression, returnByValue: true });
  return res?.result?.value;
}

async function maskPiiAndShoot(ws, filename) {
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
    document.querySelectorAll('img[alt*="profile" i], img[alt*="avatar" i], [data-testid*="avatar" i]').forEach((el) => {
      el.style.filter = 'blur(8px)';
    });
    return true;
  })()`;
  await evalJs(ws, maskExpr);
  await sleep(350);
  const shot = await sendCdp(ws, 'Page.captureScreenshot', { format: 'png' });
  const outPath = path.join(outDir, filename);
  fs.writeFileSync(outPath, Buffer.from(shot.data, 'base64'));
  console.log(`📸 Saved ${filename} (${fs.statSync(outPath).size} bytes)`);
}

async function clickAt(ws, x, y) {
  await sendCdp(ws, 'Input.dispatchMouseEvent', { type: 'mouseMoved', x, y });
  await sendCdp(ws, 'Input.dispatchMouseEvent', { type: 'mousePressed', x, y, button: 'left', clickCount: 1 });
  await sendCdp(ws, 'Input.dispatchMouseEvent', { type: 'mouseReleased', x, y, button: 'left', clickCount: 1 });
}

async function typeText(ws, text) {
  for (const ch of text) {
    await sendCdp(ws, 'Input.dispatchKeyEvent', { type: 'char', text: ch });
    await sleep(15);
  }
}

try {
  const wsUrl = await getWsEndpoint();
  const ws = new WebSocket(wsUrl);
  await new Promise((resolve, reject) => {
    ws.addEventListener('open', resolve, { once: true });
    ws.addEventListener('error', reject, { once: true });
  });

  await sendCdp(ws, 'Emulation.setDeviceMetricsOverride', {
    width: 1440,
    height: 900,
    deviceScaleFactor: 2,
    mobile: false,
  });
  await sendCdp(ws, 'Page.enable');
  await sendCdp(ws, 'Page.navigate', { url: 'https://muse.ai' });
  await sleep(6000);

  // 1. Home / chat room entry
  await maskPiiAndShoot(ws, '01-muse-home.png');

  // Left rail icon 2: "建立影片" play-triangle icon (around x=37, y=147)
  await clickAt(ws, 37, 147);
  await sleep(2500);
  await maskPiiAndShoot(ws, '02-muse-video-entry.png');

  // Inspect clickable + input elements on this panel
  const uiMap = await evalJs(ws, `(() => {
    const items = [];
    document.querySelectorAll('button, a, textarea, input, [role="tab"], [role="button"], [contenteditable="true"]').forEach((el) => {
      const r = el.getBoundingClientRect();
      if (r.width > 8 && r.height > 8) {
        items.push({
          tag: el.tagName,
          role: el.getAttribute('role') || '',
          aria: el.getAttribute('aria-label') || '',
          placeholder: el.getAttribute('placeholder') || '',
          text: (el.innerText || '').trim().slice(0, 40),
          x: Math.round(r.x + r.width / 2),
          y: Math.round(r.y + r.height / 2),
        });
      }
    });
    return items;
  })()`);
  console.log('UI_ELEMENTS:', JSON.stringify(uiMap, null, 2));

  ws.close();
  console.log('✅ EP13 Muse video-entry tour complete!');
} finally {
  chrome.kill('SIGKILL');
}
