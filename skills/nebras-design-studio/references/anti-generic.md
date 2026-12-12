# Anti-generic checklist (قائمة "لا للمظهر النمطي")

Mark each item pass / fail before the visual QA. Any **fail** blocks hand-off unless Ali's brief
asked for it explicitly (the brief wins; write that down in the report).

## Layout and composition
- [ ] The hero is not the default "big centred headline + two buttons + laptop mock-up".
      At least one of: asymmetric grid, a real product visual, an Arabic headline set as a
      typographic statement, or a section that breaks the column rhythm on purpose.
- [ ] Not every section is a row of three identical cards with an icon on top.
- [ ] Visual hierarchy: one thing is clearly the most important on each screen.
- [ ] Spacing follows the token scale (4/8/12/16/24/32/48), with generous space around key moments.

## Colour
- [ ] Only the platform's palette from `tokens.json` plus neutrals and semantic colours.
- [ ] No purple-to-blue "AI gradient" unless the platform is Play Forge and it is on-brand.
- [ ] Accent used for actions and key numbers only, not as decoration everywhere.
- [ ] Dark sections are the platform's dark token, not pure `#000`.

## Type
- [ ] An Arabic typeface is loaded and used for Arabic (not the browser fallback).
- [ ] At least three clearly different sizes; headings have tight leading, body has loose leading.
- [ ] No all-caps Latin paragraphs; no centred long paragraphs (> 3 lines).

## Imagery and icons
- [ ] No emoji used as interface icons; one consistent SVG icon set, mirrored only when directional.
- [ ] No generic stock people; generated images follow `nano-banana-web-workflow` and carry no
      fake text, logos of other companies or real faces.
- [ ] Glassmorphism, neon glow and heavy shadows only when the platform identity calls for them.

## Copy
- [ ] Headline says what the visitor gets, in their words, not "Welcome to our website".
- [ ] One primary call to action per screen; prices only from `offers.js`.
- [ ] No placeholder text, invented statistics or testimonials.

## Motion
- [ ] Every animation answers "what does this explain?" (see `motion.md`).
- [ ] Nothing loops forever in the reading area; reduced-motion respected.
