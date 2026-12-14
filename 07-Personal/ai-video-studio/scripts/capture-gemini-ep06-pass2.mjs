#!/usr/bin/env node
/**
 * Pass 2 for EP06:
 *  - 02-gemini-connectors.png: crisp Gemini Connectors / Apps toggle screen (only blur top-right avatar & narrow sidebar)
 *  - 05-google-connections.png: Google Connected Apps header & filter pills with personal app rows blurred (0 PII)
 */
import fs from 'node:fs';
import path from 'node:path';

const PORT = Number(process.argv[2] ?? '9222');
const OUT_DIR = path.resolve(
  process.cwd(),
  'public/episodes/ep06-gemini-privacy/real-ui'
);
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

async function snap(cdp, filename, maskJs) {
  await cdp.send('Runtime.evaluate', { expression: maskJs, returnByValue: true });
  await sleep(300);
  const { data } = await cdp.send('Page.captureScreenshot', { format: 'png' });
  const out = path.join(OUT_DIR, filename);
  fs.writeFileSync(out, Buffer.from(data, 'base64'));
  console.log(`✅ Saved ${filename} (${fs.statSync(out).size} bytes)`);
}

async function main() {
  const targets = await (await fetch(`http://127.0.0.1:${PORT}/json/list`)).json();
  const gemTab = targets.find(
    (t) => t.type === 'page' && (t.url.includes('gemini.google.com') || t.url.includes('google.com'))
  );
  if (!gemTab) throw new Error('找不到 Google / Gemini 分頁');

  const cdp = await createCdp(gemTab.webSocketDebuggerUrl);
  await cdp.send('Page.enable');
  await cdp.send('Runtime.enable');
  await cdp.send('Emulation.setDeviceMetricsOverride', {
    width: 1440,
    height: 900,
    deviceScaleFactor: 2,
    mobile: false,
  });

  // 1. Gemini Connectors / Extensions crisp capture
  await cdp.send('Page.navigate', { url: 'https://gemini.google.com/customize/connectors?hl=zh-TW' });
  await sleep(4500);
  await snap(
    cdp,
    '02-gemini-connectors.png',
    `(() => {
      // Blur ONLY top-right Google Account avatar & narrow left sidebar chat list (width < 360)
      document.querySelectorAll('a[aria-label*="Google 帳戶"], a[aria-label*="Google Account"], img[src*="googleusercontent.com/a/"]').forEach(el => {
        el.style.filter = 'blur(12px)';
      });
      document.querySelectorAll('nav, side-navigation-content').forEach(el => {
        const rect = el.getBoundingClientRect();
        if (rect.width > 0 && rect.width < 380) {
          el.style.filter = 'blur(14px)';
          el.style.opacity = '0.2';
        }
      });
      return 'ok';
    })()`
  );

  // 2. Google Connected Apps with personal app list blurred
  await cdp.send('Page.navigate', { url: 'https://myaccount.google.com/connections?hl=zh-TW' });
  await sleep(4000);
  await snap(
    cdp,
    '05-google-connections.png',
    `(() => {
      document.querySelectorAll('a[aria-label*="Google 帳戶"], a[aria-label*="Google Account"], img[src*="googleusercontent.com/a/"]').forEach(el => {
        el.style.filter = 'blur(12px)';
      });
      // Blur each individual connected app link row so user's personal service list stays private
      document.querySelectorAll('a[href*="/connections/link/"], [role="listitem"]').forEach(el => {
        el.style.filter = 'blur(10px)';
      });
      return 'ok';
    })()`
  );

  await cdp.send('Emulation.clearDeviceMetricsOverride');
  cdp.close();
  console.log('🎉 Pass 2 EP06 captures done!');
}

main().catch((e) => {
  console.error('❌ Error:', e);
  process.exit(1);
});
