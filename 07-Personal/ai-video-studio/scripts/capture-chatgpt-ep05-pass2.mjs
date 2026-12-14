#!/usr/bin/env node
/**
 * Follow-up capture for EP05:
 *  - 03-shared-links.png (DataControls -> 已共享的連結 -> 管理)
 *  - 05-apps-permissions.png (DataControls -> 應用程式對聯絡資訊的存取權限, plus fallback to 外掛程式)
 *  - 06-temporary-chat.png (clean Temporary Chat with left sidebar fully hidden/blurred - ZERO PII)
 */
import fs from 'node:fs';
import path from 'node:path';

const PORT = Number(process.argv[2] ?? '9222');
const OUT_DIR = path.resolve(
  process.cwd(),
  'public/episodes/ep05-chatgpt-privacy/real-ui'
);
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

async function applyStrictMask(cdp, hideSidebar = false) {
  const expr = `(() => {
    const custom = ['ck0712', 'ckchiu', 'chikai', 'CK'];
    const emailRe = /[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\\.[A-Za-z]{2,}/g;

    // Blur top-left account header in settings or entire left sidebar on main chat
    if (${hideSidebar ? 'true' : 'false'}) {
      const nav = document.querySelector('nav');
      if (nav) {
        nav.style.filter = 'blur(16px)';
        nav.style.opacity = '0.25';
      }
      // Also hide sidebar container if present
      document.querySelectorAll('[id*="sidebar"], aside').forEach(el => {
        el.style.filter = 'blur(16px)';
        el.style.opacity = '0.25';
      });
    } else {
      // Settings page: blur only the top-left profile badge & avatars
      document.querySelectorAll('img').forEach(img => {
        if (img.width <= 48) img.style.filter = 'blur(10px)';
      });
    }

    // Mask emails and custom usernames
    const walker = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT);
    const nodes = [];
    while (walker.nextNode()) {
      const n = walker.currentNode;
      const t = n.nodeValue || '';
      if (!t.trim()) continue;
      if (emailRe.test(t) || custom.some(c => t.toLowerCase().includes(c.toLowerCase()))) {
        nodes.push(n);
      }
      emailRe.lastIndex = 0;
    }
    for (const n of nodes) {
      let v = n.nodeValue || '';
      v = v.replace(emailRe, 'user***@example.com');
      for (const c of custom) {
        v = v.replace(new RegExp(c, 'gi'), 'User');
      }
      n.nodeValue = v;
      if (n.parentElement && n.parentElement.tagName !== 'BODY') {
        n.parentElement.style.filter = 'blur(6px)';
      }
    }

    // Blur any shared link title rows inside dialog tables so no private chat titles leak
    document.querySelectorAll('[role="dialog"] table tbody td:first-child, [role="dialog"] a').forEach(el => {
      el.style.filter = 'blur(8px)';
    });

    return { masked: nodes.length };
  })()`;
  return cdp.send('Runtime.evaluate', { expression: expr, returnByValue: true });
}

async function snap(cdp, name, hideSidebar = false) {
  await applyStrictMask(cdp, hideSidebar);
  await sleep(300);
  const { data } = await cdp.send('Page.captureScreenshot', { format: 'png' });
  const out = path.join(OUT_DIR, name);
  fs.writeFileSync(out, Buffer.from(data, 'base64'));
  console.log(`✅ Saved ${name} (${fs.statSync(out).size} bytes)`);
}

async function main() {
  const targets = await (await fetch(`http://127.0.0.1:${PORT}/json/list`)).json();
  const chatTab = targets.find(
    (t) => t.type === 'page' && t.url.startsWith('https://chatgpt.com') && !t.url.includes('/extension/')
  );
  if (!chatTab) throw new Error('找不到 chatgpt.com 分頁');

  const cdp = await createCdp(chatTab.webSocketDebuggerUrl);
  await cdp.send('Page.enable');
  await cdp.send('Runtime.enable');
  await cdp.send('Emulation.setDeviceMetricsOverride', {
    width: 1440,
    height: 900,
    deviceScaleFactor: 2,
    mobile: false,
  });

  // 1. Go to DataControls and click "管理" next to "已共享的連結"
  await cdp.send('Page.navigate', { url: 'https://chatgpt.com/#settings/DataControls' });
  await sleep(3000);
  const clickShared = await cdp.send('Runtime.evaluate', {
    expression: `(() => {
      const all = [...document.querySelectorAll('div, section, li')];
      const row = all.find(el => {
        const t = (el.innerText || '').trim();
        return t.startsWith('已共享的連結') && t.length < 80 && el.querySelector('button');
      });
      if (!row) return { clicked: false };
      const btn = [...row.querySelectorAll('button')].find(b => (b.innerText || '').includes('管理'));
      if (btn) { btn.click(); return { clicked: true }; }
      return { clicked: false };
    })()`,
    returnByValue: true,
  });
  console.log('Shared links click:', JSON.stringify(clickShared.result?.value));
  await sleep(1200);
  await snap(cdp, '03-shared-links.png', false);

  // Close modal via Escape, then click "應用程式對聯絡資訊的存取權限"
  await cdp.send('Input.dispatchKeyEvent', { type: 'keyDown', key: 'Escape', code: 'Escape' });
  await cdp.send('Input.dispatchKeyEvent', { type: 'keyUp', key: 'Escape', code: 'Escape' });
  await sleep(800);

  await cdp.send('Page.navigate', { url: 'https://chatgpt.com/#settings/DataControls' });
  await sleep(2200);
  const clickAppsPerm = await cdp.send('Runtime.evaluate', {
    expression: `(() => {
      const all = [...document.querySelectorAll('button, a, [role="button"], div')];
      const hit = all.find(el => {
        const t = (el.innerText || '').trim();
        return t.startsWith('應用程式對聯絡資訊的存取權限') && t.length < 90;
      });
      if (hit) { hit.click(); return { clicked: true, tag: hit.tagName }; }
      return { clicked: false };
    })()`,
    returnByValue: true,
  });
  console.log('Apps contact perm click:', JSON.stringify(clickAppsPerm.result?.value));
  await sleep(1500);
  await snap(cdp, '05-apps-permissions.png', false);

  // Clean Temporary Chat with sidebar collapsed/blurred
  await cdp.send('Page.navigate', { url: 'https://chatgpt.com/?temporary-chat=true' });
  await sleep(3000);
  // Click sidebar toggle button to collapse left sidebar cleanly if visible
  await cdp.send('Runtime.evaluate', {
    expression: `(() => {
      const btn = document.querySelector('[data-testid="close-sidebar-button"], button[aria-label*="關閉側邊欄"], button[aria-label*="Close sidebar"]');
      if (btn) btn.click();
    })()`,
  });
  await sleep(600);
  await snap(cdp, '06-temporary-chat.png', true);

  await cdp.send('Emulation.clearDeviceMetricsOverride');
  cdp.close();
  console.log('🎉 Follow-up EP05 captures done!');
}

main().catch((e) => {
  console.error('❌ Error:', e);
  process.exit(1);
});
