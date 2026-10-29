// Which hosts real sites' own pages call for data, and what each page declares
// (spec §62). One headless Chromium page per site, cookieless, main frame
// only. Writes one JSON line per site.
//
//   node measure.mjs <sites.json> <out.jsonl> [concurrency]
//
// sites.json: [{ "id": ..., "url": ... }]. Needs playwright-core.
import { chromium } from 'playwright-core';
import fs from 'node:fs';

const [, , sitesPath, outPath, conc = '4'] = process.argv;
const sites = JSON.parse(fs.readFileSync(sitesPath, 'utf8'));
const done = new Set(fs.existsSync(outPath)
  ? fs.readFileSync(outPath, 'utf8').split('\n').filter(Boolean).map(l => JSON.parse(l).id) : []);
const out = fs.createWriteStream(outPath, { flags: 'a' });
const browser = await chromium.launch(process.env.CHROMIUM_EXECUTABLE_PATH ? { executablePath: process.env.CHROMIUM_EXECUTABLE_PATH } : {});

const KEEP = new Set(['XHR', 'Fetch', 'EventSource']);
// Query strings and fragments are dropped before anything is written: public
// pages put API keys and session ids in them.
const bare = u => { try { const x = new URL(u); return x.protocol.startsWith('http') ? x.origin + x.pathname : x.protocol + '//'; } catch { return null; } };

function firstScript(init) {
  // The script nearest the call: the top frame of the stack, then async parents.
  for (let s = init && init.stack; s; s = s.parent) {
    for (const f of s.callFrames || []) if (f.url) return f.url;
  }
  return init && init.url ? init.url : null;
}

async function one(site) {
  const ctx = await browser.newContext();
  const page = await ctx.newPage();
  const cdp = await ctx.newCDPSession(page);
  await cdp.send('Network.enable');
  const reqs = new Map();
  const scripts = new Set();
  let mainFrame = null;
  cdp.on('Network.requestWillBeSent', e => {
    if (e.type === 'Script') scripts.add(bare(e.request.url));
    if (!KEEP.has(e.type)) return;
    if (mainFrame && e.frameId && e.frameId !== mainFrame) return;
    reqs.set(e.requestId, { url: bare(e.request.url), method: e.request.method, type: e.type, initiator: bare(firstScript(e.initiator) || '') });
  });
  cdp.on('Network.responseReceived', e => {
    const r = reqs.get(e.requestId); if (!r) return;
    r.status = e.response.status; r.mime = e.response.mimeType;
  });
  cdp.on('Network.loadingFinished', e => { const r = reqs.get(e.requestId); if (r) r.bytes = e.encodedDataLength; });
  cdp.on('Network.loadingFailed', e => {
    const r = reqs.get(e.requestId); if (!r) return;
    r.failed = e.errorText; if (e.corsErrorStatus) r.cors = e.corsErrorStatus.corsError;
  });
  const rec = { id: site.id, url: site.url };
  try {
    const resp = await page.goto(site.url, { waitUntil: 'load', timeout: 30000 });
    mainFrame = (await cdp.send('Page.getFrameTree')).frameTree.frame.id;
    rec.status = resp ? resp.status() : null;
    const h = resp ? await resp.allHeaders() : {};
    rec.csp = h['content-security-policy'] || null;
    await page.waitForLoadState('networkidle', { timeout: 8000 }).catch(() => {});
    await page.mouse.wheel(0, 2000).catch(() => {});
    await page.waitForTimeout(3000);
    rec.final = bare(page.url());
    rec.metaCsp = await page.evaluate(() => [...document.querySelectorAll('meta[http-equiv="Content-Security-Policy" i]')].map(m => m.content)).catch(() => []);
    const origin = new URL(rec.final).origin;
    const r = await ctx.request.get(origin + '/.well-known/related-website-set.json', { timeout: 10000, maxRedirects: 0 }).catch(() => null);
    rec.rws = r && r.status() === 200 ? (await r.text()).slice(0, 20000) : null;
  } catch (err) {
    rec.error = String(err.message || err).slice(0, 200);
  }
  rec.calls = [...reqs.values()];
  rec.scripts = [...scripts].slice(0, 400);
  await ctx.close();
  return rec;
}

const queue = sites.filter(s => !done.has(s.id));
let n = 0;
async function worker() {
  while (queue.length) {
    const s = queue.shift();
    const rec = await one(s).catch(e => ({ id: s.id, url: s.url, error: String(e).slice(0, 200), calls: [] }));
    out.write(JSON.stringify(rec) + '\n');
    n++;
    if (n % 10 === 0) console.log(`${n} done`);
  }
}
await Promise.all(Array.from({ length: Number(conc) }, worker));
out.end();
await browser.close();
console.log(`finished ${n}`);
