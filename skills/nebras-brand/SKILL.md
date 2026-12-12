---
name: nebras-brand
description: Use when building or reviewing any UI, page, email, video, or visual asset for the Nebras ecosystem (Nebras Academy, Play Forge, Nakhla Tech, Wujha, Nebras RCM). Applies each sub-platform's independent color tokens, Arabic RTL and Spanish localization rules, Tamara payment integration, and the Raed freelance-platform channel.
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
| `wujha`               | وجهة / Wujha      | Tourism & experiences                          |
| `rcm`                 | Nebras RCM        | Revenue-cycle management & medical approvals (B2B) |
| `core`                | منظومة نبراس      | Umbrella / holding pages only                  |

Audience rule: the bots and automation stack serve **business clients and platforms**, not
patients. Do not write patient-facing copy for automation flows.

## 2. Apply the tokens

- Tokens live in `references/tokens.css` (CSS custom properties) and `references/tokens.json`
  (same values, for Tailwind / Phaser / Remotion / n8n templates).
- Scope a page with `<html data-platform="academy" lang="ar" dir="rtl">`. Components only read
  semantic tokens (`--nb-primary`, `--nb-bg`, `--nb-text`, …), never raw hex values.
- **Approved palettes (owner, 2026-12-11).** Each one is fully independent:

  | Platform     | Character                                   | Primary   | Secondary | Accent    | Theme |
  | ------------ | ------------------------------------------- | --------- | --------- | --------- | ----- |
  | `playforge`  | Dark slate / obsidian with neon cyan & purple | `#06B6D4` | `#8B5CF6` | `#8B5CF6` | Dark (`#0F172A`) |
  | `nakhla`     | Deep palm green with warm earth tones       | `#14532D` | `#22C55E` | `#D97706` | Light |
  | `wujha`      | Sea blue / turquoise with sand gold (tourism & experiences) | `#0369A1` | `#0EA5E9` | `#F59E0B` | Light |
  | `rcm`        | Professional medical blue, pure white, approval green | `#1E3A8A` | `#2563EB` | `#10B981` | Light (`#FFFFFF`) |
  | `core`       | Umbrella: petrol sea with lamp-saffron light (lantern motif), approved 2026-12-12 | `#0F4C5C` | `#CFE2E6` | `#F4B740` | Light (`#FFFFFF`), petrol hero bands |

- `academy` uses the colors already in `nebras_academy.html` (`status: "in-use-unconfirmed"`).
  Tell the user when it appears in client-facing work. `core` is only for umbrella pages that
  present several platforms; there, each platform section is scoped with its own `data-platform`.
  Saffron `#F4B740` is for buttons, icons and highlights on petrol, not for text on white.
  When a palette changes, update `tokens.json` and `tokens.css` together.
- Light-theme secondary/accent colors (e.g. `#22C55E`, `#0EA5E9`, `#F59E0B`, `#10B981`) are for
  fills, icons, badges and highlights, not body text on white: they fail AA as text.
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
- **"رائد" (Raed)** is the Saudi freelance & digital-services platform, used as a **sign-up and
  service-ordering channel**, not as a payment gateway. Orders that arrive through Raed are paid
  through the approved gateways (Tamara, local digital payments) via the same payment buttons.
- Never commit API keys. Read them from environment variables only.

## 5. Checklist before you finish

1. `data-platform`, `lang`, and `dir` set on the root element.
2. No raw hex colors outside `tokens.css`.
3. Layout verified in `ar` (RTL) and at least one LTR locale (`en` or `es`).
4. `academy` palette called out to the user if they appear in client-facing work.
5. Payment secrets only from env vars; Tamara shown only on eligible amounts.

## Pairing with other skills

- `impeccable` / `ui-ux-pro-max`: use for design quality, but this skill's tokens and RTL rules win
  over any palette or font they suggest.
- `remotion-video`: pass `tokens.json` values into compositions so videos match the platform.
- `frontend-design`: same rule as `impeccable`; it sets the visual direction, the tokens here win.
- `nano-banana-web-workflow`: AI-generated visuals (mcp-image) → site → Playwright tests. Put this
  platform's hex colors into every image prompt, not only into CSS.
