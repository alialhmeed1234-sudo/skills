# Automatic visual QA (الفحص البصري الآلي)

Run this on **every** Nebras page and every client site before it goes to `abdulaziz-qa`.
Two layers: a script that catches the measurable problems, then a human-style look at the
screenshots and a Chrome DevTools pass for what a script cannot judge.

## 1. Script: `scripts/visual_qa.mjs` (Playwright)

```bash
# once per machine (AgentSandbox on Ali's PC, or any dev box)
npm i -D playwright && npx playwright install chromium

# a local file or a running dev server / preview URL
node skills/nebras-design-studio/scripts/visual_qa.mjs nebras-web/public/index.html --platform core --out qa/index-ar
node skills/nebras-design-studio/scripts/visual_qa.mjs http://localhost:3000/es --platform academy --out qa/academy-es
```

- `--platform` is the key in `tokens.json` (core, academy, playforge, nakhla, wujha, rcm).
  Without it the palette check is skipped.
- `--widths` defaults to `375,768,1440`. Add `360` for small Android phones when relevant.
- Run once **per language** (`ar`, `en`, `es`): use the page's language URL or query string.
- Output in `--out`: `report.md`, `report.json` and `shot-<width>.png` (full page). Exit code 1
  on any FAIL, so it can run in CI or before a PR.
- If the script is copied out of this repo, set `NB_TOKENS=/path/to/tokens.json`.

| Check | Level | Notes |
| --- | --- | --- |
| Horizontal overflow | FAIL | page wider than the viewport; lists the elements sticking out |
| Console errors, page errors, failed requests, HTTP ≥ 400 | FAIL | |
| Text contrast below WCAG AA | FAIL | 4.5:1, or 3:1 for large text; text on images is skipped, check it by eye |
| `lang`/`dir` mismatch | FAIL | `ar` must be `rtl`; `en`/`es` must be `ltr` |
| Infinite animation still running with reduced motion | FAIL | emulates `prefers-reduced-motion: reduce` |
| Colour outside the platform palette | WARN | neutrals always allowed; showcase sections of other platforms are acceptable if intended, say so in the report |
| Tap target under 44×44 px on mobile | WARN | fix on buttons and nav; inline text links may pass |
| Text under 12 px, image without `alt` | WARN | |

## 2. Look at the screenshots (mandatory)

Open every `shot-*.png` (Claude can read images). Check what the script cannot:
- Does the first screen at 375 px say what we offer and show the main action without scrolling?
- Arabic: no broken ligatures, no Latin fallback font, numbers and prices read correctly in RTL,
  icons with direction (arrows, chevrons) are mirrored, nothing is clipped.
- Run the anti-generic checklist (`anti-generic.md`) against the screenshots.

## 3. Chrome DevTools pass

Use the Chrome DevTools MCP server (`npx chrome-devtools-mcp@latest`, add it to the agent's MCP
config) or Chrome DevTools by hand:
1. **Device emulation** iPhone-size (375×812) and a mid-range Android with 4× CPU slowdown and
   "Fast 4G" throttling.
2. **Performance trace** of the page load: LCP under 2.5 s, CLS under 0.1, no long task over
   200 ms; record a second trace while scrolling the animated sections.
3. **Console and network**: no errors, no 404s, no mixed content, fonts and images not oversized.
4. **Rendering → Emulate CSS media `prefers-reduced-motion: reduce`** and confirm nothing moves.
5. **Lighthouse** (mobile): Accessibility ≥ 90 and Best Practices ≥ 90 are the target; record
   Performance as information. CLI alternative:
   `npx lighthouse <url> --only-categories=performance,accessibility,best-practices --chrome-flags="--headless" --output=html --output-path=qa/lighthouse.html`.

## 4. Report for abdulaziz-qa

Attach the `--out` folders and add, per page and language:
```
Page / lang: ...        Script: PASS | FAIL (n fails, n warns)
Screens checked by eye: 375 / 768 / 1440   Anti-generic: all pass | items failed: ...
DevTools: LCP ... s · CLS ... · Lighthouse a11y ... · console clean yes/no
Accepted warnings and why: ...
```
