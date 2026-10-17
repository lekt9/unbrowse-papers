import { chromium } from '/home/deck/Downloads/unbrowse-whitepaper-v3/src/node_modules/playwright-core/index.mjs';
const dir = process.env.HOME + '/Downloads/unbrowse-whitepaper-v3/prd';
const browser = await chromium.launch({ executablePath: process.env.HOME + '/.cache/ms-playwright/chromium_headless_shell-1243/chrome-headless-shell-linux64/chrome-headless-shell' });
for (const [name, w, h] of [['node',1440,900],['routes',1440,900],['wallet',1440,900],['vault',1440,900],['access',1440,900],['activity',1440,900],['mobile',1100,900]]) {
  const page = await browser.newPage({ viewport: { width: w, height: h }, deviceScaleFactor: 1.5 });
  await page.goto(`file://${dir}/mock/${name}.html`, { waitUntil: 'networkidle' });
  await page.evaluate(() => document.fonts.ready); await page.waitForTimeout(300);
  await page.screenshot({ path: `${dir}/shots/${name}.png`, clip: { x: 0, y: 0, width: w, height: h } });
  await page.close();
}
await browser.close(); console.log('shots done');
