import fs from 'node:fs';
import path from 'node:path';
import { execFileSync } from 'node:child_process';
import { createRequire } from 'node:module';
import { fileURLToPath } from 'node:url';

const require = createRequire('/Users/lewistham/.claude/skills/x-article/package.json');
const { chromium } = require('playwright-core');

const FFMPEG = '/Users/lewistham/seedance-studio/vendor/earshot/.bin/ffmpeg';
const here = path.dirname(fileURLToPath(import.meta.url));
const dir = path.resolve(here, '..');
const htmlPath = path.join(here, 'network-animation.html');
const framesDir = '/tmp/unbrowse-net-anim-frames';
const outMp4 = path.join(dir, 'images', 'network-how-it-works.mp4');
const outGif = path.join(dir, 'images', 'network-how-it-works.gif');

fs.rmSync(framesDir, { recursive: true, force: true });
fs.mkdirSync(framesDir, { recursive: true });

const TOTAL_FRAMES = 300; // 12s @ 25fps

const browser = await chromium.launch();
const ctx = await browser.newContext({ deviceScaleFactor: 1, viewport: { width: 1280, height: 720 } });
const page = await ctx.newPage();
await page.goto('file://' + htmlPath, { waitUntil: 'networkidle' });
await page.evaluate(() => { window.__playwrightDriven = true; return document.fonts.ready; });
await page.waitForTimeout(200);

const stage = await page.$('#stage');
for (let f = 0; f < TOTAL_FRAMES; f++) {
  await page.evaluate(([frame, total]) => window.setFrame(frame, total), [f, TOTAL_FRAMES]);
  const p = path.join(framesDir, `frame_${String(f).padStart(4, '0')}.png`);
  await stage.screenshot({ path: p });
}
await browser.close();

execFileSync(FFMPEG, [
  '-y', '-framerate', '25',
  '-i', path.join(framesDir, 'frame_%04d.png'),
  '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-crf', '18',
  outMp4
], { stdio: 'ignore' });

const palette = path.join(framesDir, 'palette.png');
execFileSync(FFMPEG, [
  '-y', '-framerate', '25',
  '-i', path.join(framesDir, 'frame_%04d.png'),
  '-vf', 'scale=960:-1:flags=lanczos,palettegen=stats_mode=diff',
  palette
], { stdio: 'ignore' });

execFileSync(FFMPEG, [
  '-y', '-framerate', '25',
  '-i', path.join(framesDir, 'frame_%04d.png'),
  '-i', palette,
  '-lavfi', 'scale=960:-1:flags=lanczos[x];[x][1:v]paletteuse=dither=bayer:bayer_scale=5:diff_mode=rectangle',
  outGif
], { stdio: 'ignore' });

fs.rmSync(framesDir, { recursive: true, force: true });
console.log('Rendered:', outMp4, fs.statSync(outMp4).size, 'bytes;', outGif, fs.statSync(outGif).size, 'bytes');
