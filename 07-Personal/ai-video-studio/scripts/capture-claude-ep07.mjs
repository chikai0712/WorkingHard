#!/usr/bin/env node
/**
 * EP07 (Claude Privacy & Anti-Fraud) real UI capture via Chrome DevTools Protocol (127.0.0.1:9222).
 * Captures 0-PII screenshots of Claude 2026 settings:
 *  - 01-claude-privacy.png      (Settings -> Privacy)
 *  - 02-claude-incognito.png    (New Chat -> Ghost/Incognito icon, sidebar blurred)
 *  - 03-claude-connectors.png   (Settings -> Connectors / Integrations)
 *  - 04-claude-billing.png      (Settings -> Billing, personal card/invoice/email blurred)
 */
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const __dirname = path.dirname(fileURLToPath(import.meta.url));
const PORT = Number(process.argv[2] ?? '9222');
const OUT_DIR = path.resolve(__dirname, '../public/episodes/ep07-claude-privacy/real-ui');
fs.mkdirSync(OUT_DIR, { recursive: true });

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

const COMMON_PII_MASK = `
  // 1. Blur any email addresses or personal identifiers in text nodes
  const emailRe = /[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\\.[A-Za-z]{2,}/;
  const walker = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT);
  const toBlur = new Set();
  while (walker.nextNode()) {
    const t = walker.currentNode.nodeValue || '';
    if (emailRe.test(t) || /ckchiu|chikai|goodday/i.test(t)) {
      if (walker.currentNode.parentElement) toBlur.add(walker.currentNode.parentElement);
    }
  }
  toBlur.forEach(el => {
    el.style.filter = 'blur(10px)';
    el.style.userSelect = 'none';
  });

  // 2. Blur bottom-left account button / profile badges & user avatars
  document.querySelectorAll('button[data-testid*="user"], [data-testid*="account"], [data-testid*="profile"], img[alt*="avatar" i]').forEach(el => {
    const r = el.getBoundingClientRect();
    if (r.width > 0 && r.width < 360 && r.height < 120) {
      el.style.filter = 'blur(12px)';
    }
  });
`;

async function inspectAndSnap(cdp, filename, extraMaskJs = '') {
  const evalRes = await cdp.send('Runtime.evaluate', {
    expression: `(() => {
      ${COMMON_PII_MASK}
      ${extraMaskJs}
      const url = location.href;
      const headings = Array.from(document.querySelectorAll('h1, h2, h3, label, [role="switch"]')).slice(0, 30).map(el => {
        const r = el.getBoundingClientRect();
        return {
          tag: el.tagName,
          role: el.getAttribute('role') || '',
          ariaChecked: el.getAttribute('aria-checked') || '',
          text: (el.innerText || el.getAttribute('aria-label') || '').trim().slice(0, 80),
          x: Math.round(r.x), y: Math.round(r.y), w: Math.round(r.width), h: Math.round(r.height)
        };
      });
      return JSON.stringify({ url, title: document.title, headings }, null, 2);
    })()`,
    returnByValue: true,
  });
  console.log(`\n=== ${filename} DOM Info ===`);
  console.log(evalRes?.result?.value || '(no info)');
  await sleep(350);
  const { data } = await cdp.send('Page.captureScreenshot', { format: 'png' });
  const out = path.join(OUT_DIR, filename);
  fs.writeFileSync(out, Buffer.from(data, 'base64'));
  console.log(`✅ Saved ${filename} (${fs.statSync(out).size} bytes)`);
}

async function main() {
  const targets = await (await fetch(`http://127.0.0.1:${PORT}/json/list`)).json();
  console.log('Open tabs:', targets.filter(t => t.type === 'page').map(t => t.url));
  const claudeTab = targets.find(
    (t) => t.type === 'page' && t.url.includes('claude.ai')
  );
  if (!claudeTab) throw new Error('找不到 claude.ai 分頁，請確認專用 Chrome 中已開啟並登入 claude.ai');

  const cdp = await createCdp(claudeTab.webSocketDebuggerUrl);
  await cdp.send('Page.enable');
  await cdp.send('Runtime.enable');
  await cdp.send('Emulation.setDeviceMetricsOverride', {
    width: 1440,
    height: 900,
    deviceScaleFactor: 2,
    mobile: false,
  });

  // 1. Privacy settings (2026 canonical route: /settings/data-privacy-controls)
  await cdp.send('Page.navigate', { url: 'https://claude.ai/settings/data-privacy-controls' });
  await sleep(4500);
  await inspectAndSnap(
    cdp,
    '01-claude-privacy.png',
    `
      // Blur only narrow far-left chat/profile rail if present (keep Settings subnav readable!)
      document.querySelectorAll('nav').forEach(el => {
        const r = el.getBoundingClientRect();
        if (r.x < 10 && r.width > 0 && r.width < 90) {
          // Thin icon rail is safe, blur only bottom avatar button inside it
          const btns = el.querySelectorAll('button');
          if (btns.length) btns[btns.length - 1].style.filter = 'blur(12px)';
        }
      });
    `
  );

  // 2. New Chat (Incognito / Ghost icon)
  await cdp.send('Page.navigate', { url: 'https://claude.ai/new' });
  await sleep(4500);
  await inspectAndSnap(
    cdp,
    '02-claude-incognito.png',
    `
      // Blur narrow left sidebar if expanded so no personal chat titles leak
      document.querySelectorAll('nav, aside').forEach(el => {
        const r = el.getBoundingClientRect();
        if (r.x < 20 && r.width > 120 && r.width < 380) {
          el.style.filter = 'blur(16px)';
          el.style.opacity = '0.25';
        }
      });
      // Replace personal greeting name if any (e.g. "Good afternoon, CK" -> "Good afternoon")
      document.querySelectorAll('h1, div').forEach(el => {
        if (el.children.length === 0 && /ck|chiu|chikai/i.test(el.textContent || '')) {
          el.style.filter = 'blur(10px)';
        }
      });
      // Also log all buttons in top-right area (for locating Incognito ghost button coordinates)
      const topBtns = Array.from(document.querySelectorAll('button, a')).filter(b => {
        const r = b.getBoundingClientRect();
        return r.y >= 0 && r.y < 120 && r.x > 900 && r.width > 0;
      }).map(b => {
        const r = b.getBoundingClientRect();
        return { text: (b.innerText || b.getAttribute('aria-label') || b.getAttribute('title') || '').trim(), x: Math.round(r.x), y: Math.round(r.y), w: Math.round(r.width), h: Math.round(r.height) };
      });
      console.log('TOP_RIGHT_BUTTONS:', JSON.stringify(topBtns));
    `
  );

  // 3. Connectors / Integrations
  await cdp.send('Page.navigate', { url: 'https://claude.ai/settings/connectors' });
  await sleep(4500);
  await inspectAndSnap(
    cdp,
    '03-claude-connectors.png',
    `
      // Keep connector catalog names readable, blur only bottom-left user avatar
      document.querySelectorAll('nav').forEach(el => {
        const r = el.getBoundingClientRect();
        if (r.x < 10 && r.width > 0 && r.width < 90) {
          const btns = el.querySelectorAll('button');
          if (btns.length) btns[btns.length - 1].style.filter = 'blur(12px)';
        }
      });
    `
  );

  // 4. Billing (heavily mask any personal billing/card/invoice details)
  await cdp.send('Page.navigate', { url: 'https://claude.ai/settings/billing' });
  await sleep(4500);
  await inspectAndSnap(
    cdp,
    '04-claude-billing.png',
    `
      // Blur invoice table / payment card rows / personal billing details
      document.querySelectorAll('table, tbody, tr, [class*="invoice" i], [class*="payment" i]').forEach(el => {
        const r = el.getBoundingClientRect();
        if (r.y > 420 && r.height < 400) {
          el.style.filter = 'blur(10px)';
        }
      });
      document.querySelectorAll('nav').forEach(el => {
        const r = el.getBoundingClientRect();
        if (r.x < 10 && r.width > 0 && r.width < 90) {
          const btns = el.querySelectorAll('button');
          if (btns.length) btns[btns.length - 1].style.filter = 'blur(12px)';
        }
      });
    `
  );

  await cdp.send('Emulation.clearDeviceMetricsOverride');
  cdp.close();
  console.log('\n🎉 EP07 Claude captures done!');
}

main().catch((e) => {
  console.error('❌ Capture failed:', e);
  process.exit(1);
});
