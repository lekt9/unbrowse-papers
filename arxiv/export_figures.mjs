// Export whitepaper figures 1 and 3 as tight vector PDFs for the arXiv paper.
// Run from the repo root: node arxiv/export_figures.mjs
import { chromium } from '../src/node_modules/playwright-core/index.mjs';
import { fileURLToPath } from 'node:url';
import path from 'node:path';
const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const src = 'file://' + path.join(root, 'src/whitepaper.html');
const out = path.join(root, 'arxiv/figures/');
const jobs = [[0, 'system'], [2, 'storage']];
const browser = await chromium.launch(process.env.CHROMIUM_EXECUTABLE_PATH ? { executablePath: process.env.CHROMIUM_EXECUTABLE_PATH } : {});
for (const [idx, name] of jobs) {
  const page = await browser.newPage();
  await page.goto(src, { waitUntil: 'networkidle' });
  await page.evaluate(() => document.fonts.ready);
  const box = await page.evaluate((idx) => {
    const svg = document.querySelectorAll('figure')[idx].querySelector('svg').cloneNode(true);
    // drop the unsourced latency label from the arXiv copy
    svg.querySelectorAll('text').forEach(t => { t.textContent = t.textContent.replace(/,\s*~?67\s*ms/, ''); });
    document.body.innerHTML = '';
    const vb = svg.viewBox.baseVal;
    const w = 720, h = Math.round(w * vb.height / vb.width);
    svg.setAttribute('width', w); svg.setAttribute('height', h); svg.style.display = 'block'; svg.style.maxWidth = 'none';
    document.body.appendChild(svg);
    const st = document.createElement('style');
    st.textContent = `@page { size: ${w}px ${h}px; margin: 0 } html, body { margin:0 !important; padding:0 !important; width:${w}px !important; max-width:none !important; min-height:0 !important; background:#fff } svg { margin:0 !important; }`;
    document.head.appendChild(st);
    return { w, h };
  }, idx);
  await page.waitForTimeout(300);
  await page.pdf({ path: out + name + '.pdf', preferCSSPageSize: true, printBackground: true, pageRanges: '1' });
  console.log(name, box);
  await page.close();
}
await browser.close();
