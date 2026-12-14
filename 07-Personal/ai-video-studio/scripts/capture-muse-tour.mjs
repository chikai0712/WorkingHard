#!/usr/bin/env node
/**
 * Automated Real-UI Screenshot Tour for logged-in `https://muse.ai` (Traditional Chinese).
 * Uses `.auth/browser-profile` + automatic PII blur masking BEFORE every screenshot.
 * Zero credentials stored or logged; read-only navigation (never mutates user settings!).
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
const outDir = path.resolve(process.cwd(), 'public', 'episodes', 'ep02-meta-muse', 'real-ui');
fs.mkdirSync(outDir, { recursive: true });

// Remove stale lock files if Chrome isn't running
for (const f of ['SingletonLock', 'SingletonSocket', 'SingletonCookie']) {
  const p = path.join(profileDir, f);
  if (fs.existsSync(p) || fs.lstatSync(p, { throwIfNoEntry: false })) {
    try { fs.unlinkSync(p); } catch {}
  }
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

const port = 9450 + Math.floor(Math.random() * 200);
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
  await sleep(6500);

  // Inspect clickable buttons/links and their bounding boxes so we click accurately!
  const uiMap = await evalJs(ws, `(() => {
    const items = [];
    document.querySelectorAll('button, a, [role="tab"], [role="button"]').forEach((el) => {
      const r = el.getBoundingClientRect();
      if (r.width > 8 && r.height > 8) {
        items.push({
          tag: el.tagName,
          role: el.getAttribute('role') || '',
          aria: el.getAttribute('aria-label') || '',
          title: el.getAttribute('title') || '',
          text: (el.innerText || '').trim().slice(0, 40),
          x: Math.round(r.x + r.width / 2),
          y: Math.round(r.y + r.height / 2),
        });
      }
    });
    return items;
  })()`);
  console.log('UI_ELEMENTS:', JSON.stringify(uiMap, null, 2));

  // 1. Home screen
  await maskPiiAndShoot(ws, '01-muse-home.png');

  // 2. Right panel Tab 2 (Shield / Security & Permissions) — around x=1260, y=318
  await clickAt(ws, 1260, 318);
  await sleep(2000);
  await maskPiiAndShoot(ws, '02-muse-shield.png');

  // 3. Right panel Tab 3 (Fingerprint / Identity & Memory) — around x=1368, y=318
  await clickAt(ws, 1368, 318);
  await sleep(2000);
  await maskPiiAndShoot(ws, '03-muse-identity-memory.png');

  // 4. Left rail: Tasks / Scheduled icon (5th icon down, around x=36, y=472)
  await clickAt(ws, 36, 472);
  await sleep(2200);
  await maskPiiAndShoot(ws, '04-muse-tasks.png');

  // 5. Left rail: Apps / Connectors icon (6th icon down, around x=36, y=528)
  await clickAt(ws, 36, 528);
  await sleep(2200);
  await maskPiiAndShoot(ws, '05-muse-connectors.png');

  // 6. Bottom-left `=` Settings menu icon (around x=36, y=860)
  await clickAt(ws, 36, 860);
  await sleep(2000);
  const menuItems = await evalJs(ws, `(() => {
    const items = [];
    document.querySelectorAll('button, a, [role="menuitem"], [role="button"]').forEach((el) => {
      const r = el.getBoundingClientRect();
      if (r.width > 20 && r.height > 14 && r.x < 400 && r.y > 400) {
        items.push({
          text: (el.innerText || '').trim().slice(0, 40),
          aria: el.getAttribute('aria-label') || '',
          x: Math.round(r.x + r.width / 2),
          y: Math.round(r.y + r.height / 2),
        });
      }
    });
    return items;
  })()`);
  console.log('SETTINGS_MENU:', JSON.stringify(menuItems, null, 2));
  await maskPiiAndShoot(ws, '06-muse-settings-menu.png');

  // If "設定" or "Settings" menu item exists, click it!
  const settingsBtn = (menuItems || []).find((m) => /設定|Settings/i.test(m.text || m.aria));
  if (settingsBtn) {
    await clickAt(ws, settingsBtn.x, settingsBtn.y);
    await sleep(2500);
    await maskPiiAndShoot(ws, '07-muse-settings-modal.png');

    // Inspect tabs inside Settings modal (e.g. 資料控制 / 隱私 / 連接器)
    const modalTabs = await evalJs(ws, `(() => {
      const items = [];
      document.querySelectorAll('button, [role="tab"], [role="menuitem"]').forEach((el) => {
        const r = el.getBoundingClientRect();
        const t = (el.innerText || '').trim();
        if (r.width > 30 && r.height > 18 && t) {
          items.push({ text: t.slice(0, 40), x: Math.round(r.x + r.width / 2), y: Math.round(r.y + r.height / 2) });
        }
      });
      return items;
    })()`);
    console.log('SETTINGS_TABS:', JSON.stringify(modalTabs, null, 2));

    const dataTab = (modalTabs || []).find((m) => /資料|隱私|Data|Privacy/i.test(m.text));
    if (dataTab) {
      await clickAt(ws, dataTab.x, dataTab.y);
      await sleep(2000);
      await maskPiiAndShoot(ws, '08-muse-data-controls.png');
    }

    const permTab = (modalTabs || []).find((m) => /權限|安全|Permission|Security|Sentinel/i.test(m.text));
    if (permTab) {
      await clickAt(ws, permTab.x, permTab.y);
      await sleep(2000);
      await maskPiiAndShoot(ws, '09-muse-permissions.png');
    }
  }

  ws.close();
  console.log('✅ Muse real-UI tour complete!');
} finally {
  chrome.kill('SIGKILL');
}
