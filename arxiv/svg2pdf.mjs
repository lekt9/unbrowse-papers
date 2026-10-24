// Convert the whitepaper's inline SVG figures (written by html2tex.py) to PDF,
// with the same web fonts the whitepaper PDF uses. Usage: node svg2pdf.mjs figs/
import { chromium } from '../src/node_modules/playwright-core/index.mjs';
import { readdirSync, readFileSync } from 'node:fs';
import { join, resolve } from 'node:path';

const dir = resolve(process.argv[2] || 'figs');
const fonts = '<link href="https://fonts.googleapis.com/css2?family=Source+Serif+4:ital,opsz,wght@0,8..60,300..700;1,8..60,300..700&family=JetBrains+Mono:wght@400;500&display=swap" rel="stylesheet">';
const browser = await chromium.launch(process.env.CHROMIUM_EXECUTABLE_PATH ? { executablePath: process.env.CHROMIUM_EXECUTABLE_PATH } : {});
const page = await browser.newPage();
for (const f of readdirSync(dir).filter((f) => f.endsWith('.svg')).sort()) {
  const svg = readFileSync(join(dir, f), 'utf8');
  const vb = svg.match(/viewBox="([\d.\s-]+)"/)[1].trim().split(/\s+/).map(Number);
  const [w, h] = [vb[2], vb[3]];
  const sized = svg.replace('<svg', `<svg width="${w}" height="${h}"`);
  await page.setContent(`<!doctype html><html><head><meta charset="utf-8">${fonts}<style>@page{size:${w}px ${h}px;margin:0}html,body{margin:0;padding:0}svg{display:block}</style></head><body>${sized}</body></html>`, { waitUntil: 'networkidle' });
  await page.evaluate(() => document.fonts.ready);
  await page.waitForTimeout(300);
  await page.pdf({ path: join(dir, f.replace(/\.svg$/, '.pdf')), width: `${w}px`, height: `${h}px`, printBackground: true, pageRanges: '1' });
  console.log('pdf', f);
}
await browser.close();
