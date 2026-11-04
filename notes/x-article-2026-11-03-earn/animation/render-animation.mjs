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

const CLIPS = [
  { name: '01-how-it-works',   start: 0,   end: 120 },
  { name: '02-loop',           start: 120, end: 220 },
  { name: '03-split',          start: 220, end: 320 },
  { name: '04-bond-and-stake', start: 320, end: 420 },
  { name: '05-penalties',      start: 420, end: 520 },
];

const browser = await chromium.launch();
const ctx = await browser.newContext({ deviceScaleFactor: 1, viewport: { width: 1920, height: 1080 } });
const page = await ctx.newPage();
await page.goto('file://' + htmlPath, { waitUntil: 'networkidle' });
await page.evaluate(() => { window.__playwrightDriven = true; return document.fonts.ready; });
await page.waitForTimeout(200);
const stage = await page.$('#stage');

const framesDir = '/tmp/unbrowse-distinct-clips';
fs.rmSync(framesDir, { recursive: true, force: true });
fs.mkdirSync(framesDir, { recursive: true });

for (let f = 0; f < 520; f++) {
  await page.evaluate((frame) => window.setFrame(frame, 520), f);
  const p = path.join(framesDir, `frame_${String(f).padStart(4, '0')}.png`);
  await stage.screenshot({ path: p });
}
await browser.close();

for (const clip of CLIPS) {
  const clipDir = path.join(framesDir, clip.name);
  fs.mkdirSync(clipDir, { recursive: true });
  let idx = 0;
  for (let f = clip.start; f < clip.end; f++) {
    fs.symlinkSync(
      path.join(framesDir, `frame_${String(f).padStart(4, '0')}.png`),
      path.join(clipDir, `f_${String(idx++).padStart(4, '0')}.png`)
    );
  }
  const outMp4 = path.join(dir, 'images', `${clip.name}.mp4`);
  const outGif = path.join(dir, 'images', `${clip.name}.gif`);

  execFileSync(FFMPEG, [
    '-y', '-framerate', '25',
    '-i', path.join(clipDir, 'f_%04d.png'),
    '-vf', 'scale=1280:720:flags=lanczos',
    '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-crf', '18',
    outMp4
  ], { stdio: 'ignore' });

  execFileSync(FFMPEG, [
    '-y', '-i', outMp4,
    '-vf', 'scale=800:450:flags=lanczos,split[s0][s1];[s0]palettegen=max_colors=64[p];[s1][p]paletteuse=dither=none',
    outGif
  ], { stdio: 'ignore' });

  console.log(`Rendered ${clip.name}: MP4 ${(fs.statSync(outMp4).size/1024).toFixed(0)} KB, GIF ${(fs.statSync(outGif).size/1024).toFixed(0)} KB`);
}

// Render 5-clip overview contact sheet to verify all 5 are visually distinct
execFileSync(FFMPEG, [
  '-y',
  '-i', path.join(framesDir, 'frame_0100.png'),
  '-i', path.join(framesDir, 'frame_0185.png'),
  '-i', path.join(framesDir, 'frame_0285.png'),
  '-i', path.join(framesDir, 'frame_0385.png'),
  '-i', path.join(framesDir, 'frame_0485.png'),
  '-filter_complex', '[0:v][1:v][2:v][3:v][4:v]xstack=inputs=5:layout=0_0|w0_0|w0+w1_0|0_h0|w0_h0,scale=1600:-1',
  '-frames:v', '1', '-update', '1',
  '/Users/lewistham/work/unbrowse-papers/notes/x-article-2026-11-03-earn/images/_distinct_sheet.png'
], { stdio: 'ignore' });

fs.rmSync(framesDir, { recursive: true, force: true });
