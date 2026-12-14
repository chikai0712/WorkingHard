#!/usr/bin/env node
/**
 * Targeted Real-UI capture of Muse's exact Traditional Chinese Settings,
 * Connectors, Data Controls, Approved Tools (核可工具), and Identity/Memory (身分).
 * Strictly read-only navigation + automatic PII blur masking!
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

const customBlurList = (loadEnvLocal().PII_BLUR_STRINGS ?? '')
  .split(',')
  .map((s) => s.trim())
  .filter(Boolean);

const profileDir = path.resolve(process.cwd(), '.auth', 'browser-profile');
const outDir = path.resolve(process.cwd(), 'public', 'episodes', 'ep02-meta-muse', 'real-ui');
fs.mkdirSync(outDir, { recursive: true });

for (const f of ['SingletonLock', 'SingletonSocket', 'SingletonCookie']) {
  const p = path.join(profileDir, f);
  try { fs.unlinkSync(p); } catch {}
}

function findChromeBin() {
  const candidates =
    process.platform === 'win32'
      ? [
          path.join(process.env['PROGRAMFILES'] || 'C:\\Program Files', 'Google\\Chrome\\Application\\chrome.exe'),
          path.join(process.env['PROGRAMFILES(X86)'] || 'C:\\Program Files (x86)', 'Google\\Chrome\\Application\\chrome.exe'),
          path.join(process.env['LOCALAPPDATA'] || '', 'Google\\Chrome\\Application\\chrome.exe'),
          path.join(process.env['PROGRAMFILES(X86)'] || 'C:\\Program Files (x86)', 'Microsoft\\Edge\\Application\\msedge.exe'),
          path.join(process.env['PROGRAMFILES'] || 'C:\\Program Files', 'Microsoft\\Edge\\Application\\msedge.exe'),
        ]
      : [
          '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',
          '/usr/bin/google-chrome',
          '/usr/bin/chromium',
        ];
  for (const c of candidates) {
    if (c && fs.existsSync(c)) return c;
  }
  throw new Error('找不到 Chrome/Edge 瀏覽器，請先安裝 Google Chrome！');
}

const port = 9480 + Math.floor(Math.random() * 150);
const chrome = spawn(
  findChromeBin(),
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

async function evalJs(ws, expression) {
  const res = await sendCdp(ws, 'Runtime.evaluate', { expression, returnByValue: true });
  return res?.result?.value;
}

async function clickAt(ws, x, y) {
  await sendCdp(ws, 'Input.dispatchMouseEvent', { type: 'mouseMoved', x, y });
  await sendCdp(ws, 'Input.dispatchMouseEvent', { type: 'mousePressed', x, y, button: 'left', clickCount: 1 });
  await sendCdp(ws, 'Input.dispatchMouseEvent', { type: 'mouseReleased', x, y, button: 'left', clickCount: 1 });
}

async function maskPiiAndShoot(ws, filename) {
  await evalJs(
    ws,
    `(() => {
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
          if (tn.parentElement) tn.parentElement.style.filter = 'blur(9px)';
        }
      }
      document.querySelectorAll('img[alt*="profile" i], img[alt*="avatar" i], [data-testid*="avatar" i]').forEach((el) => {
        el.style.filter = 'blur(8px)';
      });
    })()`
  );
  await sleep(300);
  const shot = await sendCdp(ws, 'Page.captureScreenshot', { format: 'png' });
  const outPath = path.join(outDir, filename);
  fs.writeFileSync(outPath, Buffer.from(shot.data, 'base64'));
  console.log(`📸 Saved ${filename} (${fs.statSync(outPath).size} bytes)`);
}

try {
  const ws = new WebSocket(await getWsEndpoint());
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
  await sleep(6500);

  // 1. Click exact "核可工具" button (aria-label="核可工具" at x=1221, y=320)
  await clickAt(ws, 1221, 320);
  await sleep(2200);
  await maskPiiAndShoot(ws, 'real-01-approved-tools.png');

  // 2. Click exact "身分" button (aria-label="身分" at x=1301, y=320)
  await clickAt(ws, 1301, 320);
  await sleep(2200);
  await maskPiiAndShoot(ws, 'real-02-identity-memory.png');

  // 3. Click exact "設定" bottom-left gear/menu (x=36, y=868), then click "設定 ⌘," (x=188, y=870)
  await clickAt(ws, 36, 868);
  await sleep(1400);
  await clickAt(ws, 188, 870);
  await sleep(2500);
  await maskPiiAndShoot(ws, 'real-03-settings-general.png');

  // Discover all sidebar tabs inside the Settings modal/page!
  const tabs = await evalJs(
    ws,
    `(() => {
      const res = [];
      document.querySelectorAll('button, a, [role="tab"], [role="menuitem"], [role="option"]').forEach((el) => {
        const r = el.getBoundingClientRect();
        const t = (el.innerText || '').trim().replace(/\\s+/g, ' ');
        if (r.width > 24 && r.height > 16 && r.y > 40 && r.y < 860 && t && t.length < 30) {
          res.push({ text: t, x: Math.round(r.x + r.width / 2), y: Math.round(r.y + r.height / 2) });
        }
      });
      return res;
    })()`
  );
  console.log('SETTINGS_MODAL_TABS:', JSON.stringify(tabs, null, 2));

  // Click each relevant settings tab (連接器 / 工具 / 資料控制 / 隱私 / 權限 / 帳戶)
  const wanted = [
    { file: 'real-04-settings-connectors.png', re: /連接|連結|應用程式|整合|工具|Connector|App|Integration/i },
    { file: 'real-05-settings-data-privacy.png', re: /資料|隱私|Data|Privacy/i },
    { file: 'real-06-settings-permissions.png', re: /權限|安全|核可|Permission|Security|Safety/i },
    { file: 'real-07-settings-memory.png', re: /記憶|個人化|Memory|Personalization/i },
  ];

  for (const w of wanted) {
    const match = (tabs || []).find((t) => w.re.test(t.text));
    if (match) {
      console.log(`Clicking tab "${match.text}" (${match.x}, ${match.y}) -> ${w.file}`);
      await clickAt(ws, match.x, match.y);
      await sleep(2200);
      await maskPiiAndShoot(ws, w.file);
    }
  }

  ws.close();
  console.log('✅ Settings capture complete!');
} finally {
  chrome.kill('SIGKILL');
}
