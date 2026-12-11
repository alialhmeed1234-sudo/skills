# Arabic RTL, English and Spanish

## Locales

| Locale | Direction | Default font token   | Notes                                        |
| ------ | --------- | -------------------- | -------------------------------------------- |
| `ar`   | `rtl`     | `--nb-font-arabic`   | Default for all Saudi-facing surfaces        |
| `en`   | `ltr`     | `--nb-font-latin`    | B2B partners, investors                      |
| `es`   | `ltr`     | `--nb-font-latin`    | Spanish-speaking clients (when enabled)      |

Set all three on the root: `<html lang="ar" dir="rtl" data-platform="rcm">`. In Next.js, derive
`dir` from the locale in the root layout (`const dir = locale === 'ar' ? 'rtl' : 'ltr'`).

## Layout rules

- Use logical CSS only: `margin-inline-start`, `padding-inline-end`, `inset-inline-start`,
  `border-start-start-radius`, `text-align: start`. Tailwind: `ms-*`, `me-*`, `ps-*`, `pe-*`,
  `start-*`, `end-*`, `text-start`, and the `rtl:` / `ltr:` variants.
- Mirror: back/forward arrows, chevrons, breadcrumbs, progress bars, sliders, drawer side.
- Do not mirror: logos, play/pause/media controls, clocks, charts' numeric axes, code blocks,
  phone numbers, and Latin brand names (Play Forge, Nebras RCM) inside Arabic text.
- Wrap mixed-direction fragments (emails, order IDs, English product names) in
  `<bdi>` or `<span dir="ltr">` so punctuation does not jump.
- Arabic needs more line height than Latin: use `line-height: 1.7` for Arabic body text,
  `1.5` for Latin. Never use letter-spacing on Arabic text.
- Phaser.js games: render Arabic with a font loaded through CSS `@font-face` before the scene
  starts, and set `rtl: true` on text objects.

## Numbers, money and dates

```ts
// Money: always pass the currency explicitly. Default SAR.
new Intl.NumberFormat(locale === 'ar' ? 'ar-SA' : locale, { style: 'currency', currency: 'SAR' }).format(299);
// Dates: Gregorian calendar by default; opt into Hijri only when the product asks for it.
new Intl.DateTimeFormat('ar-SA-u-ca-gregory', { dateStyle: 'long' }).format(new Date());
```

Decide once per product whether Arabic UI uses Arabic-Indic digits (٠١٢) or Latin digits (012)
and apply it consistently (`ar-SA-u-nu-latn` forces Latin digits).

## Copy

- Arabic copy is written natively, not machine-translated from English. Keep business tone
  (عملاء الأعمال), not patient-facing.
- Spanish: use neutral Latin-American/International Spanish unless a market is specified; use
  `usted` for B2B.
- Keep translation strings in message files (`messages/ar.json`, `messages/en.json`,
  `messages/es.json`) and never concatenate translated fragments.
