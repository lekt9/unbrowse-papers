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

// Add Act 6 (360..435) to network-animation.html for 05-penalties animated security ledger,
// and render each clip range as its own launch-video MP4 + GIF!
const CLIPS = [
  { name: '01-how-it-works', start: 0,   end: 135 }, // Terminal caret push -> Live walk -> Kept as a route (67 ms)
  { name: '02-loop',         start: 135, end: 205 }, // Terminal JSON -> 67 ms hero spawn -> 999 agents no VM
  { name: '03-split',        start: 205, end: 305 }, // Node City -> My routes 55% / 30% / 5% payout split
  { name: '04-bond-and-stake', start: 435, end: 525 }, // Animated 0 -> 710 UNB bond fill + verifier code checks
  { name: '05-penalties',    start: 525, end: 615 }, // Animated Security Ledger: honest bugs $0 vs fraud burns bond
  { name: 'network-how-it-works', start: 0, end: 360 } // Full 5-act overview film
];

const browser = await chromium.launch();
const ctx = await browser.newContext({ deviceScaleFactor: 1, viewport: { width: 1920, height: 1080 } });
const page = await ctx.newPage();
await page.goto('file://' + htmlPath, { waitUntil: 'networkidle' });
await page.evaluate(() => { window.__playwrightDriven = true; return document.fonts.ready; });
await page.waitForTimeout(200);
const stage = await page.$('#stage');

const framesDir = '/tmp/unbrowse-all-clips-frames';
fs.rmSync(framesDir, { recursive: true, force: true });
fs.mkdirSync(framesDir, { recursive: true });

for (let f = 0; f < 615; f++) {
  await page.evaluate((frame) => window.setFrame(frame, 615), f);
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

fs.rmSync(framesDir, { recursive: true, force: true });
