#!/usr/bin/env node
/**
 * Capture PII-masked Traditional Chinese ChatGPT Settings screenshots for EP05
 * by attaching to an already-open local Chrome DevTools port (default 9222).
 *
 * Strictly READ-ONLY: only navigates/opens Settings tabs and blurs all PII
 * (emails, usernames, avatars, left sidebar chat titles) before capturing PNGs.
 * Never modifies user settings or deletes data.
 */
import fs from 'node:fs';
import path from 'node:path';

const PORT = Number(process.argv[2] ?? '9222');
const OUT_DIR = path.resolve(
  process.cwd(),
  'public/episodes/ep05-chatgpt-privacy/real-ui'
);
fs.mkdirSync(OUT_DIR, { recursive: true });

function loadCustomPiiStrings() {
  const envPath = path.resolve(process.cwd(), '.env.local');
  const extras = ['ck0712', 'ckchiu', 'chikai'];
  if (!fs.existsSync(envPath)) return extras;
  for (const raw of fs.readFileSync(envPath, 'utf-8').split('\n')) {
    const line = raw.trim();
    if (!line.startsWith('PII_BLUR_STRINGS=')) continue;
    const vals = line
      .slice('PII_BLUR_STRINGS='.length)
      .split(',')
      .map((s) => s.trim())
      .filter(Boolean);
    extras.push(...vals);
  }
  return [...new Set(extras)];
}

const PII_STRINGS = loadCustomPiiStrings();
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));

function createCdp(wsUrl) {
  return new Promise((resolve, reject) => {
    const ws = new WebSocket(wsUrl);
    let seq = 1;
    const pending = new Map();
    ws.addEventListener('open', () => {
      resolve({
        send(method, params = {}) {
          const id = seq++;
          return new Promise((res, rej) => {
            pending.set(id, { res, rej });
            ws.send(JSON.stringify({ id, method, params }));
          });
        },
        close() {
          ws.close();
        },
      });
    });
    ws.addEventListener('message', (ev) => {
      const msg = JSON.parse(String(ev.data));
      if (msg.id && pending.has(msg.id)) {
        const { res, rej } = pending.get(msg.id);
        pending.delete(msg.id);
        if (msg.error) rej(new Error(`${msg.error.message}`));
        else res(msg.result);
      }
    });
    ws.addEventListener('error', (err) => reject(err));
  });
}

async function applyPiiMask(cdp) {
  const expr = `(() => {
    const custom = ${JSON.stringify(PII_STRINGS)};
    const emailRe = /[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\\.[A-Za-z]{2,}/g;
    const phoneRe = /(\\+?\\d[\\d\\s-]{7,}\\d)/g;

    // 1. Blur left sidebar chat history & bottom-left account button
    document.querySelectorAll('nav, aside, [data-testid="profile-button"], [data-testid*="history"]').forEach(el => {
      el.querySelectorAll('a, li, [data-testid*="history"], img').forEach(sub => {
        sub.style.filter = 'blur(10px)';
      });
    });

    // 2. Blur all user avatar images
    document.querySelectorAll('img').forEach(img => {
      const alt = (img.alt || '').toLowerCase();
      const src = (img.src || '').toLowerCase();
      if (alt.includes('user') || alt.includes('profile') || alt.includes('使用者') || src.includes('googleusercontent') || src.includes('gravatar') || img.width <= 48) {
        img.style.filter = 'blur(10px)';
      }
    });

    // 3. Mask emails, phones, and custom usernames in visible text nodes
    const walker = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT);
    const toMask = [];
    while (walker.nextNode()) {
      const node = walker.currentNode;
      const txt = node.nodeValue || '';
      if (!txt.trim()) continue;
      const lower = txt.toLowerCase();
      if (emailRe.test(txt) || custom.some(c => c && lower.includes(c.toLowerCase()))) {
        toMask.push(node);
      }
      emailRe.lastIndex = 0;
    }
    for (const node of toMask) {
      let v = node.nodeValue || '';
      v = v.replace(emailRe, 'user***@example.com');
      for (const c of custom) {
        if (!c) continue;
        v = v.replace(new RegExp(c.replace(/[.*+?^$\{\}()|[\\]\\\\]/g, '\\\\$&'), 'gi'), 'User***');
      }
      node.nodeValue = v;
      if (node.parentElement) {
        node.parentElement.style.filter = 'blur(5px)';
      }
    }

    // 4. Blur any phone number inside settings dialogs
    document.querySelectorAll('[role="dialog"] *').forEach(el => {
      if (el.children.length === 0 && phoneRe.test(el.textContent || '')) {
        el.style.filter = 'blur(7px)';
      }
      phoneRe.lastIndex = 0;
    });

    return { maskedTextNodes: toMask.length };
  })()`;
  return cdp.send('Runtime.evaluate', { expression: expr, returnByValue: true });
}

async function capturePng(cdp, filename) {
  await applyPiiMask(cdp);
  await sleep(300);
  const { data } = await cdp.send('Page.captureScreenshot', { format: 'png' });
  const out = path.join(OUT_DIR, filename);
  fs.writeFileSync(out, Buffer.from(data, 'base64'));
  console.log(`✅ Saved ${filename} (${fs.statSync(out).size} bytes)`);
}

async function listSettingsTabs(cdp) {
  const res = await cdp.send('Runtime.evaluate', {
    expression: `(() => {
      const dialog = document.querySelector('[role="dialog"]');
      if (!dialog) return { open: false, tabs: [] };
      const tabs = [...dialog.querySelectorAll('[role="tab"], button')].map(el => ({
        role: el.getAttribute('role') || el.tagName,
        text: (el.innerText || '').trim().replace(/\\s+/g, ' '),
        selected: el.getAttribute('aria-selected'),
      })).filter(x => x.text && x.text.length < 40);
      return { open: true, tabs };
    })()`,
    returnByValue: true,
  });
  return res.result?.value;
}

async function clickDialogTab(cdp, keywords) {
  const res = await cdp.send('Runtime.evaluate', {
    expression: `(() => {
      const kws = ${JSON.stringify(keywords)};
      const dialog = document.querySelector('[role="dialog"]') || document.body;
      const els = [...dialog.querySelectorAll('[role="tab"], button')];
      for (const kw of kws) {
        const hit = els.find(el => (el.innerText || '').trim().includes(kw));
        if (hit) {
          hit.click();
          return { clicked: (hit.innerText || '').trim() };
        }
      }
      return { clicked: null };
    })()`,
    returnByValue: true,
  });
  return res.result?.value;
}

async function main() {
  const targets = await (await fetch(`http://127.0.0.1:${PORT}/json/list`)).json();
  const chatTab = targets.find(
    (t) => t.type === 'page' && t.url.startsWith('https://chatgpt.com') && !t.url.includes('/extension/')
  );
  if (!chatTab) {
    throw new Error('找不到已登入的 chatgpt.com 分頁，請確認視窗仍開著！');
  }

  const cdp = await createCdp(chatTab.webSocketDebuggerUrl);
  await cdp.send('Page.enable');
  await cdp.send('Runtime.enable');
  await cdp.send('Emulation.setDeviceMetricsOverride', {
    width: 1440,
    height: 900,
    deviceScaleFactor: 2,
    mobile: false,
  });

  // 1. Navigate to Data Controls settings
  await cdp.send('Page.navigate', { url: 'https://chatgpt.com/#settings/DataControls' });
  await sleep(3500);
  let info = await listSettingsTabs(cdp);
  console.log('Settings modal state:', JSON.stringify(info));

  // If hash didn't auto-open dialog, click profile button -> Settings
  if (!info?.open) {
    await cdp.send('Runtime.evaluate', {
      expression: `(() => {
        const btn = document.querySelector('[data-testid="accounts-profile-button"], [data-testid="profile-button"]');
        if (btn) btn.click();
      })()`,
    });
    await sleep(800);
    await clickDialogTab(cdp, ['設定', 'Settings']);
    await sleep(1200);
    info = await listSettingsTabs(cdp);
    console.log('After profile click, settings modal:', JSON.stringify(info));
  }

  // Capture 01: Data Controls
  await clickDialogTab(cdp, ['資料控制項', '資料控制', 'Data controls']);
  await sleep(1000);
  await capturePng(cdp, '01-data-controls.png');

  // Capture 03: Shared Links modal (click "管理" next to 分享連結 if present)
  const sharedRes = await cdp.send('Runtime.evaluate', {
    expression: `(() => {
      const dialog = document.querySelector('[role="dialog"]');
      if (!dialog) return { clicked: false };
      const rows = [...dialog.querySelectorAll('div')];
      const row = rows.find(d => {
        const t = (d.innerText || '');
        return (t.includes('分享連結') || t.includes('已分享的連結') || t.includes('Shared links')) && d.querySelector('button') && t.length < 120;
      });
      if (!row) return { clicked: false };
      const btn = [...row.querySelectorAll('button')].find(b => /管理|Manage/i.test(b.innerText || ''));
      if (btn) { btn.click(); return { clicked: true, label: btn.innerText }; }
      return { clicked: false };
    })()`,
    returnByValue: true,
  });
  console.log('Shared links button:', JSON.stringify(sharedRes.result?.value));
  if (sharedRes.result?.value?.clicked) {
    await sleep(1200);
    await capturePng(cdp, '03-shared-links.png');
    // Press Escape to close nested Shared Links dialog back to Settings
    await cdp.send('Input.dispatchKeyEvent', { type: 'keyDown', key: 'Escape', code: 'Escape' });
    await cdp.send('Input.dispatchKeyEvent', { type: 'keyUp', key: 'Escape', code: 'Escape' });
    await sleep(800);
  }

  // Capture 02: Personalization / Memory
  let r2 = await clickDialogTab(cdp, ['個人化', 'Personalization']);
  console.log('Personalization tab:', JSON.stringify(r2));
  await sleep(1000);
  await capturePng(cdp, '02-personalization-memory.png');

  // Capture 04: Security / MFA
  let r4 = await clickDialogTab(cdp, ['安全性', 'Security']);
  console.log('Security tab:', JSON.stringify(r4));
  await sleep(1000);
  await capturePng(cdp, '04-security-mfa.png');

  // Capture 05: Connected Apps / Apps
  let r5 = await clickDialogTab(cdp, ['連接的應用程式', '應用程式', 'Apps', 'Connected apps', '連接器']);
  console.log('Connected apps tab:', JSON.stringify(r5));
  await sleep(1000);
  await capturePng(cdp, '05-connected-apps.png');

  // Capture 06: Temporary Chat
  await cdp.send('Page.navigate', { url: 'https://chatgpt.com/?temporary-chat=true' });
  await sleep(3000);
  await capturePng(cdp, '06-temporary-chat.png');

  // Reset device metrics back to normal so user's browser stays comfy
  await cdp.send('Emulation.clearDeviceMetricsOverride');
  cdp.close();
  console.log('🎉 Done capturing EP05 ChatGPT screenshots!');
}

main().catch((err) => {
  console.error('❌ Capture failed:', err);
  process.exit(1);
});
