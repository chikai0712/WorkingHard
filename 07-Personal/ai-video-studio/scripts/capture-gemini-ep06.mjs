#!/usr/bin/env node
/**
 * Capture strictly PII-masked 2026 Traditional Chinese Google Gemini & Google Account
 * privacy/security screenshots for EP06 via existing local Chrome DevTools port (9222).
 *
 * Strictly READ-ONLY: never clicks destructive actions or changes settings.
 */
import fs from 'node:fs';
import path from 'node:path';

const PORT = Number(process.argv[2] ?? '9222');
const OUT_DIR = path.resolve(
  process.cwd(),
  'public/episodes/ep06-gemini-privacy/real-ui'
);
fs.mkdirSync(OUT_DIR, { recursive: true });

function loadPiiStrings() {
  const envPath = path.resolve(process.cwd(), '.env.local');
  const extras = ['ck0712', 'ckchiu', 'chikai', 'goodday', '邱', 'Chiu'];
  if (!fs.existsSync(envPath)) return extras;
  for (const raw of fs.readFileSync(envPath, 'utf-8').split('\n')) {
    const line = raw.trim();
    if (!line.startsWith('PII_BLUR_STRINGS=')) continue;
    extras.push(
      ...line
        .slice('PII_BLUR_STRINGS='.length)
        .split(',')
        .map((s) => s.trim())
        .filter(Boolean)
    );
  }
  return [...new Set(extras)];
}

const PII_STRINGS = loadPiiStrings();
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

async function applyStrictGooglePiiMask(cdp, opts = {}) {
  const { blurHistory = false, hideLeftNav = false } = opts;
  const expr = `(() => {
    const custom = ${JSON.stringify(PII_STRINGS)};
    const emailRe = /[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\\.[A-Za-z]{2,}/g;
    const phoneRe = /(\\+?\\d[\\d\\s-]{7,}\\d)/g;

    // 1. Blur ALL Google avatars & profile buttons
    document.querySelectorAll('img').forEach(img => {
      const src = (img.src || '').toLowerCase();
      const alt = (img.alt || '').toLowerCase();
      if (src.includes('googleusercontent.com/a/') || src.includes('lh3.googleusercontent') || alt.includes('google 帳戶') || alt.includes('account') || alt.includes('個人資料') || (img.width <= 48 && img.height <= 48 && img.width >= 24)) {
        img.style.filter = 'blur(12px)';
      }
    });
    document.querySelectorAll('a[aria-label*="Google 帳戶"], a[aria-label*="Google Account"], [data-ogsr-up]').forEach(el => {
      el.style.filter = 'blur(12px)';
    });

    // 2. Optionally hide Gemini left chat sidebar so private chats never leak
    if (${hideLeftNav ? 'true' : 'false'}) {
      document.querySelectorAll('bard-sidenav, side-navigation-content, [class*="sidenav"], nav').forEach(el => {
        el.style.filter = 'blur(16px)';
        el.style.opacity = '0.2';
      });
    }

    // 3. On myactivity page, blur individual past activity log cards below the top settings panel
    if (${blurHistory ? 'true' : 'false'}) {
      document.querySelectorAll('[data-date], [jsname="x3Eknd"], c-wiz c-wiz[data-p*="activity"]').forEach(el => {
        el.style.filter = 'blur(10px)';
      });
    }

    // 4. Mask emails, phones, device names, and custom PII strings
    const walker = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT);
    const nodes = [];
    while (walker.nextNode()) {
      const n = walker.currentNode;
      const t = n.nodeValue || '';
      if (!t.trim()) continue;
      const lower = t.toLowerCase();
      if (emailRe.test(t) || phoneRe.test(t) || custom.some(c => c && lower.includes(c.toLowerCase()))) {
        nodes.push(n);
      }
      emailRe.lastIndex = 0;
      phoneRe.lastIndex = 0;
    }
    for (const n of nodes) {
      let v = n.nodeValue || '';
      v = v.replace(emailRe, 'user***@gmail.com');
      v = v.replace(phoneRe, '09**-***-***');
      for (const c of custom) {
        if (!c) continue;
        v = v.replace(new RegExp(c.replace(/[.*+?^$\{\}()|[\\]\\\\]/g, '\\\\$&'), 'gi'), 'User');
      }
      n.nodeValue = v;
      if (n.parentElement && n.parentElement.tagName !== 'BODY') {
        n.parentElement.style.filter = 'blur(6px)';
      }
    }
    return { masked: nodes.length, url: location.href, title: document.title };
  })()`;
  return cdp.send('Runtime.evaluate', { expression: expr, returnByValue: true });
}

async function snap(cdp, filename, opts = {}) {
  const res = await applyStrictGooglePiiMask(cdp, opts);
  await sleep(400);
  const { data } = await cdp.send('Page.captureScreenshot', { format: 'png' });
  const out = path.join(OUT_DIR, filename);
  fs.writeFileSync(out, Buffer.from(data, 'base64'));
  console.log(`✅ Saved ${filename} (${fs.statSync(out).size} bytes)`, JSON.stringify(res.result?.value));
}

async function main() {
  const targets = await (await fetch(`http://127.0.0.1:${PORT}/json/list`)).json();
  const gemTab = targets.find(
    (t) => t.type === 'page' && (t.url.includes('gemini.google.com') || t.url.includes('google.com'))
  );
  if (!gemTab) throw new Error('找不到已登入的 Google / Gemini 分頁！');

  const cdp = await createCdp(gemTab.webSocketDebuggerUrl);
  await cdp.send('Page.enable');
  await cdp.send('Runtime.enable');
  await cdp.send('Emulation.setDeviceMetricsOverride', {
    width: 1440,
    height: 900,
    deviceScaleFactor: 2,
    mobile: false,
  });

  // 1. Gemini Apps Activity (History + AI model training + Auto-delete)
  await cdp.send('Page.navigate', { url: 'https://myactivity.google.com/product/gemini?hl=zh-TW' });
  await sleep(4500);
  await snap(cdp, '01-gemini-activity.png', { blurHistory: true });

  // 2. Gemini Extensions / Apps settings
  await cdp.send('Page.navigate', { url: 'https://gemini.google.com/apps?hl=zh-TW' });
  await sleep(4500);
  await snap(cdp, '02-gemini-apps.png', { hideLeftNav: true });

  // 3. Gemini Privacy Hub / Settings page in app (fallback check on /extensions too if /apps redirects)
  await cdp.send('Page.navigate', { url: 'https://gemini.google.com/extensions?hl=zh-TW' });
  await sleep(4000);
  await snap(cdp, '03-gemini-extensions.png', { hideLeftNav: true });

  // 4. Google Account Security (2FA, Passkey, Devices)
  await cdp.send('Page.navigate', { url: 'https://myaccount.google.com/security?hl=zh-TW' });
  await sleep(4500);
  await snap(cdp, '04-google-security.png', {});

  // 5. Google Third-Party App Connections
  await cdp.send('Page.navigate', { url: 'https://myaccount.google.com/connections?hl=zh-TW' });
  await sleep(4500);
  await snap(cdp, '05-google-connections.png', {});

  // Return tab cleanly to Gemini home
  await cdp.send('Page.navigate', { url: 'https://gemini.google.com/app?hl=zh-TW' });
  await sleep(1000);
  await cdp.send('Emulation.clearDeviceMetricsOverride');
  cdp.close();
  console.log('🎉 Done capturing EP06 Gemini screenshots!');
}

main().catch((err) => {
  console.error('❌ Error:', err);
  process.exit(1);
});
