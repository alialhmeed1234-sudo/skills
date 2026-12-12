#!/usr/bin/env node
// Nebras automatic visual QA (الفحص البصري الآلي).
//
// Opens a page in headless Chromium at phone, tablet and desktop widths and checks:
//   - horizontal overflow (no sideways scroll at 375 px)           -> FAIL
//   - console errors, page errors and failed requests              -> FAIL
//   - text contrast below WCAG AA                                  -> FAIL
//   - <html lang>/<dir> mismatch (ar must be rtl, en/es ltr)       -> FAIL
//   - colours outside the platform palette (tokens.json)           -> WARN
//   - tap targets under 44x44 px on mobile, text under 12 px       -> WARN
//   - images without alt                                          -> WARN
//   - infinite animations still running with reduced motion        -> FAIL
// and saves a full-page screenshot per viewport for a human (or Claude) to look at.
//
// Usage:
//   node visual_qa.mjs <url-or-file> --platform core [--out qa-report] [--widths 375,768,1440]
//   node visual_qa.mjs public/index.html --platform core --out qa/index
// Exit code 1 when any FAIL is found, so it can gate a PR or a deploy.
//
// Needs Playwright (`npm i -D playwright` + `npx playwright install chromium`).

import { chromium } from 'playwright';
import { mkdir, readFile, writeFile } from 'node:fs/promises';
import { existsSync } from 'node:fs';
import path from 'node:path';
import { fileURLToPath, pathToFileURL } from 'node:url';

const here = path.dirname(fileURLToPath(import.meta.url));
// NB_TOKENS lets you point at tokens.json when the script is copied elsewhere.
const TOKENS = process.env.NB_TOKENS || path.resolve(here, '../../nebras-brand/references/tokens.json');

function parseArgs(argv) {
  const opts = { target: argv[0], platform: null, out: 'qa-report', widths: [375, 768, 1440] };
  for (let i = 1; i < argv.length; i += 2) {
    const [k, v] = [argv[i], argv[i + 1]];
    if (k === '--platform') opts.platform = v;
    else if (k === '--out') opts.out = v;
    else if (k === '--widths') opts.widths = v.split(',').map(Number);
  }
  if (!opts.target) throw new Error('Pass a URL or an HTML file path as the first argument.');
  return opts;
}

const hexToRgb = (h) => {
  const m = h.replace('#', '');
  return [0, 2, 4].map((i) => parseInt(m.slice(i, i + 2), 16));
};

// Allowed colours: the chosen platform's tokens + shared semantic colours.
// Neutrals (low saturation greys, white, black) are always allowed and filtered in the page.
async function allowedPalette(platform) {
  const t = JSON.parse(await readFile(TOKENS, 'utf8'));
  if (platform && !t.platforms[platform]) {
    throw new Error(`Unknown platform "${platform}". Use one of: ${Object.keys(t.platforms).join(', ')}`);
  }
  const hexes = Object.values(t.shared.semantic);
  if (platform) {
    for (const v of Object.values(t.platforms[platform])) {
      if (typeof v === 'string' && /^#[0-9a-f]{6}$/i.test(v)) hexes.push(v);
    }
  }
  return hexes.map(hexToRgb);
}

// Runs inside the page. Returns raw findings for one viewport.
function inspectPage({ palette, checkPalette, mobile }) {
  const parse = (c) => {
    const m = c && c.match(/rgba?\(([^)]+)\)/);
    if (!m) return null;
    const p = m[1].split(/[ ,/]+/).filter(Boolean).map(Number);
    return { r: p[0], g: p[1], b: p[2], a: p.length > 3 ? p[3] : 1 };
  };
  const lum = ({ r, g, b }) => {
    const f = (v) => { v /= 255; return v <= 0.03928 ? v / 12.92 : ((v + 0.055) / 1.055) ** 2.4; };
    return 0.2126 * f(r) + 0.7152 * f(g) + 0.0722 * f(b);
  };
  const ratio = (a, b) => { const [x, y] = [lum(a), lum(b)].sort((p, q) => q - p); return (x + 0.05) / (y + 0.05); };
  const blend = (top, under) => ({
    r: top.r * top.a + under.r * (1 - top.a),
    g: top.g * top.a + under.g * (1 - top.a),
    b: top.b * top.a + under.b * (1 - top.a), a: 1,
  });
  // Effective background: walk up until an opaque colour; give up on background images.
  const bgOf = (el) => {
    const layers = [];
    for (let n = el; n; n = n.parentElement) {
      const cs = getComputedStyle(n);
      if (cs.backgroundImage && cs.backgroundImage !== 'none') return null;
      const c = parse(cs.backgroundColor);
      if (c && c.a > 0) { layers.push(c); if (c.a >= 1) break; }
    }
    let base = { r: 255, g: 255, b: 255, a: 1 };
    for (let i = layers.length - 1; i >= 0; i--) base = blend(layers[i], base);
    return base;
  };
  const visible = (el) => {
    const r = el.getBoundingClientRect();
    const cs = getComputedStyle(el);
    return r.width > 0 && r.height > 0 && cs.visibility !== 'hidden' && cs.display !== 'none' && Number(cs.opacity) > 0.05;
  };
  const describe = (el) => {
    let s = el.tagName.toLowerCase();
    if (el.id) s += `#${el.id}`;
    else if (el.classList.length) s += '.' + [...el.classList].slice(0, 2).join('.');
    const txt = (el.innerText || el.getAttribute('aria-label') || '').trim().replace(/\s+/g, ' ').slice(0, 40);
    return txt ? `${s} "${txt}"` : s;
  };

  const out = { overflow: [], contrast: [], offPalette: {}, smallTargets: [], tinyText: [], noAlt: [], lang: null };
  const html = document.documentElement;
  out.lang = { lang: html.getAttribute('lang'), dir: html.getAttribute('dir') || getComputedStyle(html).direction };
  const vw = window.innerWidth;
  out.scrollWidth = html.scrollWidth;
  out.viewport = vw;

  const all = [...document.body.querySelectorAll('*')].filter(visible);
  for (const el of all) {
    const r = el.getBoundingClientRect();
    const cs = getComputedStyle(el);
    // Overflow: element sticks out of the viewport and the page is scrollable sideways.
    if ((r.right > vw + 1 || r.left < -1) && cs.position !== 'fixed' && out.overflow.length < 15) {
      out.overflow.push(`${describe(el)} (left ${Math.round(r.left)}, right ${Math.round(r.right)})`);
    }
    // Text checks only on elements that own text.
    const ownText = [...el.childNodes].some((n) => n.nodeType === 3 && n.textContent.trim());
    if (ownText) {
      const fg = parse(cs.color);
      const bg = bgOf(el);
      const size = parseFloat(cs.fontSize);
      const bold = Number(cs.fontWeight) >= 700;
      if (fg && bg) {
        const c = ratio(blend(fg, bg), bg);
        const large = size >= 24 || (bold && size >= 18.66);
        const need = large ? 3 : 4.5;
        if (c < need && out.contrast.length < 25) out.contrast.push(`${describe(el)} ${c.toFixed(2)}:1 (needs ${need}:1)`);
      }
      if (size < 12 && out.tinyText.length < 15) out.tinyText.push(`${describe(el)} ${size}px`);
    }
    if (mobile && el.matches('a[href], button, [role=button], input:not([type=hidden]), select, textarea')) {
      if ((r.width < 44 || r.height < 44) && out.smallTargets.length < 20) {
        out.smallTargets.push(`${describe(el)} ${Math.round(r.width)}x${Math.round(r.height)}`);
      }
    }
    if (el.tagName === 'IMG' && !el.hasAttribute('alt') && out.noAlt.length < 15) out.noAlt.push(describe(el));
    if (checkPalette) {
      for (const prop of ['color', 'backgroundColor', 'borderTopColor']) {
        if (prop === 'borderTopColor' && parseFloat(cs.borderTopWidth) === 0) continue;
        const c = parse(cs[prop]);
        if (!c || c.a === 0) continue;
        const max = Math.max(c.r, c.g, c.b), min = Math.min(c.r, c.g, c.b);
        if (max - min < 24) continue; // neutral grey/white/black: always allowed
        const near = palette.some(([r, g, b]) => Math.abs(r - c.r) + Math.abs(g - c.g) + Math.abs(b - c.b) <= 30);
        if (!near) {
          const key = `rgb(${c.r}, ${c.g}, ${c.b})`;
          out.offPalette[key] ??= describe(el);
        }
      }
    }
  }
  return out;
}

async function main() {
  const opts = parseArgs(process.argv.slice(2));
  const url = /^https?:|^file:/.test(opts.target)
    ? opts.target
    : existsSync(opts.target) ? pathToFileURL(path.resolve(opts.target)).href : opts.target;
  const palette = await allowedPalette(opts.platform);
  await mkdir(opts.out, { recursive: true });

  const browser = await chromium.launch();
  const report = { url, platform: opts.platform, date: new Date().toISOString(), viewports: [], fails: [], warns: [] };

  for (const width of opts.widths) {
    const mobile = width < 600;
    const ctx = await browser.newContext({ viewport: { width, height: mobile ? 812 : 900 }, isMobile: mobile, hasTouch: mobile });
    const page = await ctx.newPage();
    const errors = [];
    page.on('console', (m) => { if (m.type() === 'error') errors.push(`console: ${m.text().slice(0, 200)}`); });
    page.on('pageerror', (e) => errors.push(`pageerror: ${e.message.slice(0, 200)}`));
    page.on('requestfailed', (r) => errors.push(`requestfailed: ${r.url().slice(0, 150)} (${r.failure()?.errorText})`));
    page.on('response', (r) => { if (r.status() >= 400) errors.push(`http ${r.status()}: ${r.url().slice(0, 150)}`); });

    await page.goto(url, { waitUntil: 'networkidle', timeout: 45000 }).catch((e) => errors.push(`goto: ${e.message}`));
    // Scroll through once so lazy images and scroll reveals run, then return to the top.
    await page.evaluate(async () => {
      for (let y = 0; y < document.body.scrollHeight; y += window.innerHeight) { window.scrollTo(0, y); await new Promise((r) => setTimeout(r, 120)); }
      window.scrollTo(0, 0);
    });
    await page.waitForTimeout(600);

    const shot = path.join(opts.out, `shot-${width}.png`);
    await page.screenshot({ path: shot, fullPage: true });
    const f = await page.evaluate(inspectPage, { palette, checkPalette: Boolean(opts.platform), mobile });
    report.viewports.push({ width, screenshot: shot, errors, ...f });

    const tag = `[${width}px]`;
    if (f.scrollWidth > f.viewport + 1) report.fails.push(`${tag} horizontal overflow: page is ${f.scrollWidth}px wide. ${f.overflow.slice(0, 5).join('; ')}`);
    errors.forEach((e) => report.fails.push(`${tag} ${e}`));
    f.contrast.forEach((c) => report.fails.push(`${tag} contrast ${c}`));
    if (mobile) f.smallTargets.forEach((t) => report.warns.push(`${tag} tap target under 44px: ${t}`));
    f.tinyText.forEach((t) => report.warns.push(`${tag} text under 12px: ${t}`));
    f.noAlt.forEach((t) => report.warns.push(`${tag} image without alt: ${t}`));
    // Palette is the same at every width: report it once (first viewport) to keep the list short.
    if (width === opts.widths[0]) Object.entries(f.offPalette).forEach(([c, where]) => report.warns.push(`${tag} colour ${c} not in ${opts.platform} palette (first seen on ${where})`));
    await ctx.close();
  }

  // Language and direction (checked once).
  const { lang, dir } = report.viewports[0].lang;
  const base = (lang || '').slice(0, 2).toLowerCase();
  if (!lang) report.fails.push('<html> has no lang attribute');
  else if (base === 'ar' && dir !== 'rtl') report.fails.push(`lang="${lang}" but dir is "${dir}" (must be rtl)`);
  else if ((base === 'en' || base === 'es') && dir === 'rtl') report.fails.push(`lang="${lang}" but dir is rtl (must be ltr)`);

  // Reduced motion: no infinite animations should still be running.
  const ctx = await browser.newContext({ viewport: { width: 375, height: 812 }, reducedMotion: 'reduce' });
  const page = await ctx.newPage();
  await page.goto(url, { waitUntil: 'networkidle', timeout: 45000 }).catch(() => {});
  await page.waitForTimeout(800);
  const looping = await page.evaluate(() => document.getAnimations()
    .filter((a) => a.playState === 'running' && a.effect?.getTiming().iterations === Infinity)
    .map((a) => (a.effect?.target?.tagName || '?').toLowerCase() + (a.animationName ? ` (${a.animationName})` : ''))
    .slice(0, 10));
  looping.forEach((l) => report.fails.push(`[reduced-motion] infinite animation still running: ${l}`));
  await ctx.close();
  await browser.close();

  report.verdict = report.fails.length ? 'FAIL' : 'PASS';
  await writeFile(path.join(opts.out, 'report.json'), JSON.stringify(report, null, 2));
  const md = [
    `# Visual QA: ${report.verdict}`,
    `URL: ${url}  ·  platform: ${opts.platform ?? '(not set: palette not checked)'}  ·  ${report.date}`,
    `Screenshots: ${report.viewports.map((v) => v.screenshot).join(', ')}`,
    '', `## Fails (${report.fails.length})`, ...report.fails.map((x) => `- ${x}`),
    '', `## Warnings (${report.warns.length})`, ...report.warns.map((x) => `- ${x}`),
    '', 'Next: look at each screenshot yourself (the script cannot judge taste), then run the',
    'anti-generic checklist in references/anti-generic.md.',
  ].join('\n');
  await writeFile(path.join(opts.out, 'report.md'), md);
  console.log(md);
  process.exit(report.fails.length ? 1 : 0);
}

main().catch((e) => { console.error(e); process.exit(2); });
