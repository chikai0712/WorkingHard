#!/usr/bin/env node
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
  const candidates = ['/Applications/Google Chrome.app/Contents/MacOS/Google Chrome', '/usr/bin/google-chrome', '/usr/bin/chromium'];
  for (const c of candidates) if (c && fs.existsSync(c)) return c;
  throw new Error('找不到 Chrome/Edge 瀏覽器！');
}
const port = 9950 + Math.floor(Math.random() * 200);
const chrome = spawn(findChromeBin(), [
  '--headless=new', '--disable-gpu', '--hide-scrollbars', '--no-sandbox',
  `--remote-debugging-port=${port}`, '--window-size=1440,900', `--user-data-dir=${profileDir}`, 'about:blank',
], { stdio: 'ignore' });
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
let msgId = 1;
async function getWsEndpoint() {
  for (let i = 0; i < 45; i++) {
    try {
      const res = await fetch(`http://127.0.0.1:${port}/json/list`);
      const targets = await res.json();
      const t = targets.find((t) => t.type === 'page' && t.webSocketDebuggerUrl);
      if (t) return t.webSocketDebuggerUrl;
    } catch {}
    await sleep(200);
  }
  throw new Error('timeout');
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
        if (msg.error) reject(new Error(msg.error.message)); else resolve(msg.result);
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
    await sleep(20);
  }
}
try {
  const wsUrl = await getWsEndpoint();
  const ws = new WebSocket(wsUrl);
  await new Promise((resolve, reject) => {
    ws.addEventListener('open', resolve, { once: true });
    ws.addEventListener('error', reject, { once: true });
  });
  await sendCdp(ws, 'Emulation.setDeviceMetricsOverride', { width: 1440, height: 900, deviceScaleFactor: 2, mobile: false });
  await sendCdp(ws, 'Page.enable');
  await sendCdp(ws, 'Page.navigate', { url: 'https://www.meta.ai/' });
  await sleep(6000);
  await shoot(ws, '05-metaai-agegate.png');

  // Select year dropdown -> pick an option, then click 繼續
  const selectInfo = await evalJs(ws, `(() => {
    const sel = document.querySelector('select');
    if (!sel) return null;
    const r = sel.getBoundingClientRect();
    return { x: Math.round(r.x + r.width/2), y: Math.round(r.y + r.height/2) };
  })()`);
  console.log('SELECT:', JSON.stringify(selectInfo));
  if (selectInfo) {
    await evalJs(ws, `(() => {
      const sel = document.querySelector('select');
      sel.value = '1995';
      sel.dispatchEvent(new Event('change', { bubbles: true }));
    })()`);
    await sleep(500);
  }
  const continueBtn = await evalJs(ws, `(() => {
    const btns = Array.from(document.querySelectorAll('button'));
    const b = btns.find(b => (b.innerText||'').includes('繼續'));
    if (!b) return null;
    const r = b.getBoundingClientRect();
    return { x: Math.round(r.x + r.width/2), y: Math.round(r.y + r.height/2) };
  })()`);
  console.log('CONTINUE:', JSON.stringify(continueBtn));
  if (continueBtn) {
    await clickAt(ws, continueBtn.x, continueBtn.y);
    await sleep(3000);
  }
  await shoot(ws, '06-metaai-after-agegate.png');

  const box = await evalJs(ws, `(() => {
    const el = document.querySelector('textarea, [contenteditable="true"]');
    if (!el) return null;
    const r = el.getBoundingClientRect();
    return { x: Math.round(r.x + r.width/2), y: Math.round(r.y + r.height/2) };
  })()`);
  console.log('BOX:', JSON.stringify(box));
  if (box) {
    await clickAt(ws, box.x, box.y);
    await sleep(400);
    await typeText(ws, '幫我畫一隻戴著黃色閃電徽章的卡通吉祥物，可愛風格');
    await shoot(ws, '07-metaai-typed.png');
    await sendCdp(ws, 'Input.dispatchKeyEvent', { type: 'keyDown', windowsVirtualKeyCode: 13, key: 'Enter' });
    await sendCdp(ws, 'Input.dispatchKeyEvent', { type: 'keyUp', windowsVirtualKeyCode: 13, key: 'Enter' });
    await sleep(10000);
    await shoot(ws, '08-metaai-result.png');
  }
  ws.close();
  console.log('done');
} finally {
  chrome.kill('SIGKILL');
}
