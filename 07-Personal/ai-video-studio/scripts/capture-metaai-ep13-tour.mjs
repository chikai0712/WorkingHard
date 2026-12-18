#!/usr/bin/env node
/**
 * Real-UI screenshot tour for EP13 — official https://www.meta.ai (guest mode, zero login).
 * Read-only: types one public, non-personal test prompt, never submits personal/PII data.
 */
import fs from 'node:fs';
import path from 'node:path';
import { spawn } from 'node:child_process';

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

const port = 9850 + Math.floor(Math.random() * 200);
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

async function shoot(ws, filename) {
  await sleep(300);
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
    await sleep(25);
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
  await sendCdp(ws, 'Page.navigate', { url: 'https://www.meta.ai/' });
  await sleep(6000);

  await shoot(ws, '01-metaai-home.png');

  const uiMap = await evalJs(ws, `(() => {
    const items = [];
    document.querySelectorAll('button, a, textarea, input, [role="tab"], [role="button"], [contenteditable="true"]').forEach((el) => {
      const r = el.getBoundingClientRect();
      if (r.width > 8 && r.height > 8) {
        items.push({
          tag: el.tagName,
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

  // Click the chat textbox and type a public, non-personal demo prompt
  const box = (uiMap || []).find((e) => e.tag === 'TEXTAREA' || /詢問|Ask|Message/i.test(e.placeholder || ''));
  if (box) {
    await clickAt(ws, box.x, box.y);
    await sleep(400);
    await typeText(ws, '幫我畫一隻戴著黃色閃電徽章的卡通吉祥物，風格可愛');
    await shoot(ws, '02-metaai-typed-prompt.png');
    await sendCdp(ws, 'Input.dispatchKeyEvent', { type: 'keyDown', windowsVirtualKeyCode: 13, key: 'Enter' });
    await sendCdp(ws, 'Input.dispatchKeyEvent', { type: 'keyUp', windowsVirtualKeyCode: 13, key: 'Enter' });
    await sleep(9000);
    await shoot(ws, '03-metaai-response.png');
  }

  // Scroll down to footer area to see data/privacy info links available to guests
  await evalJs(ws, 'window.scrollTo(0, document.body.scrollHeight)');
  await sleep(1000);
  await shoot(ws, '04-metaai-footer.png');

  ws.close();
  console.log('✅ EP13 meta.ai tour complete!');
} finally {
  chrome.kill('SIGKILL');
}
