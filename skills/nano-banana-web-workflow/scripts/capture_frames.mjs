// Capture a page's animation as numbered PNG frames, to turn into a demo video with ffmpeg.
//
// Usage:
//   npm i -D playwright && npx playwright install chromium
//   node capture_frames.mjs http://localhost:3000 --seconds 6 --fps 30 --out artifacts/frames \
//        --click "[data-variant=mango]"
//   ffmpeg -framerate 30 -i artifacts/frames/%04d.png -c:v libx264 -pix_fmt yuv420p demo.mp4
//
// --click (optional, repeatable) clicks a selector at an even interval during the capture,
// for example to walk through each product variant.

import { chromium } from 'playwright';
import { mkdir } from 'node:fs/promises';
import path from 'node:path';

function parseArgs(argv) {
  const opts = { url: argv[0], seconds: 6, fps: 30, out: 'artifacts/frames', width: 1440, height: 900, clicks: [] };
  for (let i = 1; i < argv.length; i += 2) {
    const [key, val] = [argv[i], argv[i + 1]];
    if (key === '--seconds') opts.seconds = Number(val);
    else if (key === '--fps') opts.fps = Number(val);
    else if (key === '--out') opts.out = val;
    else if (key === '--width') opts.width = Number(val);
    else if (key === '--height') opts.height = Number(val);
    else if (key === '--click') opts.clicks.push(val);
  }
  if (!opts.url) throw new Error('Pass the page URL as the first argument.');
  return opts;
}

const opts = parseArgs(process.argv.slice(2));
await mkdir(opts.out, { recursive: true });

const browser = await chromium.launch();
const page = await browser.newPage({ viewport: { width: opts.width, height: opts.height } });
await page.goto(opts.url, { waitUntil: 'networkidle' });

const total = Math.round(opts.seconds * opts.fps);
// Spread the clicks evenly over the capture.
const clickEvery = opts.clicks.length ? Math.floor(total / (opts.clicks.length + 1)) : Infinity;
let nextClick = 0;

for (let i = 0; i < total; i++) {
  if (i > 0 && i % clickEvery === 0 && nextClick < opts.clicks.length) {
    await page.click(opts.clicks[nextClick++]);
  }
  const file = path.join(opts.out, `${String(i).padStart(4, '0')}.png`);
  await page.screenshot({ path: file });
  // Screenshots are slower than real time, so wait one frame of page time between shots.
  await page.waitForTimeout(1000 / opts.fps);
}

await browser.close();
console.log(`Saved ${total} frames to ${opts.out}`);
