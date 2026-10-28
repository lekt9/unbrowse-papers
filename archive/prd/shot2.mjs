import { chromium } from '/home/deck/Downloads/unbrowse-whitepaper-v3/src/node_modules/playwright-core/index.mjs';
const dir = process.env.HOME + '/Downloads/unbrowse-whitepaper-v3/prd';
const browser = await chromium.launch({ executablePath: process.env.HOME + '/.cache/ms-playwright/chromium_headless_shell-1243/chrome-headless-shell-linux64/chrome-headless-shell' });
for (const name of ['overview','routes','wallet','vault','access','activity','mobile']) {
  const w = name==='mobile'?1100:1440;
  const page = await browser.newPage({ viewport: { width: w, height: 900 }, deviceScaleFactor: 1.5 });
  await page.goto(`file://${dir}/mock2/${name}.html`, { waitUntil: 'networkidle' });
  await page.evaluate(() => document.fonts.ready); await page.waitForTimeout(300);
  let h = 900;
  if (name!=='mobile') {
    h = await page.evaluate(() => { const c=document.querySelector('.content'); const last=c.lastElementChild.getBoundingClientRect(); return Math.max(640, Math.ceil(last.bottom + 32)); });
    await page.evaluate((hh) => { document.querySelector('.win').style.height = hh+'px'; }, h);
  }
  await page.screenshot({ path: `${dir}/shots2/${name}.png`, clip: { x: 0, y: 0, width: w, height: h } });
  await page.close();
}
await browser.close(); console.log('shots done');
