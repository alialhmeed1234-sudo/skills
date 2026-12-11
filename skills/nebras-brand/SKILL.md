---
name: nebras-brand
description: Use when building or reviewing any UI, page, email, video, or visual asset for the Nebras ecosystem (Nebras Academy, Play Forge, Nakhla Tech, Wujha, Nebras RCM). Applies each sub-platform's independent color tokens, Arabic RTL and Spanish localization rules, and the Tamara / "Raed" payment integration conventions.
license: Proprietary (Nebras). Internal use only.
---

# Nebras Brand System (هوية منظومة نبراس)

This skill keeps every surface in the Nebras ecosystem on-brand. Each sub-platform has its
**own** visual identity. Never mix palettes between platforms on one surface, and never fall back
to a generic "Nebras blue" when the platform is known.

## 1. Identify the platform first

Before writing any UI, decide which platform the surface belongs to. Ask if it is not clear.

| Key (`data-platform`) | Arabic name       | Domain focus                                   |
| --------------------- | ----------------- | ---------------------------------------------- |
| `academy`             | أكاديمية نبراس    | Healthcare training & employment               |
| `playforge`           | Play Forge        | Medical & technical serious games (Phaser.js)  |
| `nakhla`              | نخلة تك           | Palm-waste & agricultural sustainability       |
| `wujha`               | وجهة / Wujha      | (scope to be confirmed by the owner)           |
| `rcm`                 | Nebras RCM        | Revenue-cycle management for B2B clients       |
| `core`                | منظومة نبراس      | Umbrella / holding pages only                  |

Audience rule: the bots and automation stack serve **business clients and platforms**, not
patients. Do not write patient-facing copy for automation flows.

## 2. Apply the tokens

- Tokens live in `references/tokens.css` (CSS custom properties) and `references/tokens.json`
  (same values, for Tailwind / Phaser / Remotion / n8n templates).
- Scope a page with `<html data-platform="academy" lang="ar" dir="rtl">`. Components only read
  semantic tokens (`--nb-primary`, `--nb-bg`, `--nb-text`, …), never raw hex values.
- **Status of the palettes:** only `academy` has colors already in use in the codebase
  (`nebras_academy.html`). Every other palette is a **PLACEHOLDER** marked `status: "placeholder"`
  in `tokens.json`. Do not present placeholder colors to a client as final. When the owner
  confirms real colors, update `tokens.json` and `tokens.css` together and flip the status.
- Contrast: body text must reach WCAG AA (4.5:1) against `--nb-bg` and `--nb-surface`. Check after
  any token change.

## 3. Language and direction

Read `references/rtl-i18n.md` before building layout. Summary:

- Arabic (`ar`, RTL) is the default. English (`en`) and Spanish (`es`) are LTR variants.
- Use CSS logical properties (`margin-inline-start`, `padding-inline`, `inset-inline-end`) and
  never hard-code `left` / `right` for layout.
- Mirror directional icons (arrows, chevrons, progress) in RTL; do not mirror logos, media
  controls, or numbers.
- Format money and dates with `Intl` and the active locale; currency is `SAR` unless stated.

## 4. Payments

Read `references/payments.md` before touching checkout. Summary:

- **Tamara** (Saudi BNPL) is supported for monthly subscriptions and service purchases where the
  plan qualifies. Show the Tamara widget/badge only on eligible amounts.
- **"رائد" (Raed)** is listed by the owner as a payment option, but the provider is **not yet
  identified**. Treat it as a placeholder adapter behind the same `PaymentProvider` interface and
  flag it in the PR / reply until confirmed.
- Never commit API keys. Read them from environment variables only.

## 5. Checklist before you finish

1. `data-platform`, `lang`, and `dir` set on the root element.
2. No raw hex colors outside `tokens.css`.
3. Layout verified in `ar` (RTL) and at least one LTR locale (`en` or `es`).
4. Placeholder palettes or the Raed adapter called out to the user if they appear in the work.
5. Payment secrets only from env vars; Tamara shown only on eligible amounts.

## Pairing with other skills

- `impeccable` / `ui-ux-pro-max`: use for design quality, but this skill's tokens and RTL rules win
  over any palette or font they suggest.
- `remotion-video`: pass `tokens.json` values into compositions so videos match the platform.
