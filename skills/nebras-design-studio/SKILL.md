---
name: nebras-design-studio
description: Use when designing, building or reviewing any website, landing page or UI for Nebras or a Nebras client, to make it distinctive (not template-looking), mobile-first, RTL/LTR correct and on-brand, and to run the automatic visual QA (Playwright + Chrome DevTools) before handing it to abdulaziz-qa.
license: Proprietary (Nebras). Internal use only.
---

# Nebras Design Studio (استوديو التصميم)

One playbook for `sadan-designer` (look and feel), `rayan-fullstack` (build) and `abdulaziz-qa`
(gate). It sits on top of the skills already in this repo and does not replace them:

| Need | Read |
| --- | --- |
| Brand tokens, RTL, payments | `skills/nebras-brand/SKILL.md` (always first) |
| Bold aesthetic direction | `skills/frontend-design/SKILL.md` |
| Critique / audit / polish commands | `skills/impeccable/SKILL.md` |
| Searchable palettes, fonts, UX rules | `skills/ui-ux-pro-max/SKILL.md` |
| Generated images, demo videos | `skills/nano-banana-web-workflow/SKILL.md` |
| Motion rules in detail | `references/motion.md` |
| The anti-generic checklist | `references/anti-generic.md` |
| How to run the visual QA | `references/visual-qa.md` and `scripts/visual_qa.mjs` |

The ideas here are inspired by the public docs of UI/UX Pro Max, Impeccable, React Bits and
Motion (motion.dev). The text is our own; see "Sources and licences" at the end.

## 1. The standard in one paragraph

A Nebras page must look like it was designed **for this platform and this audience**, not
assembled from a starter template. It has one clear idea per screen, a real point of view in
type and composition, the platform's own palette (never mixed), motion that explains rather than
decorates, and it works first on a 375 px phone in Arabic, then in English and Spanish.

## 2. Workflow (every new page or redesign)

1. **Brief (5 lines).** Platform key, audience, the one action we want, language(s), and the
   *mode*: persuade (landing), operate (dashboard/form), read (article/guide).
2. **Direction.** Write one sentence naming the visual world, e.g. "lantern light over petrol
   sea: deep petrol fields, saffron only where the eye must land" (core) or "clinical calm:
   white space, navy type, green only for approved states" (rcm). Pick it from the brand, not
   from a trend.
3. **Type first.** Choose the Arabic face (IBM Plex Sans Arabic or Tajawal) and a Latin partner,
   set a scale with real contrast between levels (for example 14/16/20/28/44/64 px), line-height
   1.6–1.8 for Arabic body text.
4. **Layout.** Mobile 375 px first, then 768 and 1440. Use logical properties only
   (`margin-inline-start`, `ps-*`), `min-width: 0` on flex/grid children, `clamp()` for type.
5. **Motion pass** per `references/motion.md`.
6. **Anti-generic pass** per `references/anti-generic.md`: fix every "fail" item.
7. **Automatic visual QA** (`references/visual-qa.md`): run the script on every page at 375,
   768 and 1440 px in each language, read the screenshots, fix, rerun until it says PASS.
8. **Hand-off** to `abdulaziz-qa` with the QA report folder and the screenshots.

## 3. Distinctive, not decorative

- Components read `--nb-*` variables, never raw hex (tokens: `skills/nebras-brand/references/tokens.css`).
- Use the accent colour sparingly: about 10% of the surface, where the action or the key number is.
- One signature element per platform, repeated with restraint: core = lantern glow and arch
  shapes; nakhla = palm-frond line pattern; wujha = horizon line and sand gradient; playforge =
  neon grid; rcm = calm cards with status chips; academy = progress paths.
- Real content beats filler: real screenshots of our product, real Arabic copy, no lorem ipsum,
  no stock "smiling team" photos, no invented numbers or testimonials.
- Arabic is designed, not translated: headlines are written for Arabic first and wrap well.

## 4. Mobile and accessibility floor (blocking)

- No horizontal scroll at 375 px; nothing wider than the viewport.
- Tap targets at least 44×44 px with 8 px between them.
- Text contrast WCAG AA: 4.5:1 body, 3:1 for large text (≥ 24 px, or ≥ 18.7 px bold).
- Body text ≥ 16 px on mobile, no text under 12 px.
- `<html lang dir>` correct per language; images have `alt`; focus is visible.
- `prefers-reduced-motion: reduce` removes movement (opacity fades only).
- No console errors and no failed requests on load.

## 5. Sources and licences

Inspiration only; nothing below is copied into this skill.
- UI/UX Pro Max (MIT) — vendored separately in `skills/ui-ux-pro-max`.
- Impeccable (Apache-2.0) — vendored separately in `skills/impeccable`.
- React Bits by David Haz — https://github.com/DavidHDev/react-bits — licence **MIT + Commons
  Clause**: we may use its components inside our sites and client sites, but must not resell
  the components themselves as a product (for example a paid component pack). Note the licence
  in the client hand-off if a component is used.
- Motion (motion.dev, formerly Framer Motion, MIT) — https://motion.dev/docs — for React
  animation; plain CSS transitions are preferred where they are enough.
