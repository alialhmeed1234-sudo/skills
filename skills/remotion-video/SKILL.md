---
name: remotion-video
description: Use when producing programmatic videos with code (Remotion + React) for Nebras platforms, such as promo clips, course intros, Instagram reels, or data explainers. Installs Remotion's official agent skills and applies Nebras brand tokens and Arabic RTL rules to compositions.
---

# Remotion Video Production (إنتاج الفيديو بالكود)

Remotion renders React components into MP4/WebM videos. This skill is a thin Nebras layer on top
of **Remotion's official agent skills** (https://github.com/remotion-dev/skills), which are not
vendored here because that repository publishes no open-source license. Install them from
upstream so they stay current.

## 1. Install the official skills

```bash
# Inside a Remotion project
npx remotion skills add
# Anywhere else
npx skills add remotion-dev/skills
```

Then use `/remotion-best-practices` (umbrella), `/remotion-create`, `/remotion-markup`,
`/remotion-captions`, and `/remotion-render` as needed.

New project: `npx create-video@latest --skills`.

## 2. License check (mandatory before commercial use)

Remotion is not MIT-licensed. It is free for individuals and small teams, but companies above
Remotion's size threshold need a paid Company License. Read https://www.remotion.dev/docs/license
and confirm Nebras's license status with the owner before rendering videos for clients or ads.

## 3. Nebras conventions

- **Brand:** load colors and fonts from `nebras-brand/references/tokens.json` for the target
  platform (`academy`, `playforge`, `nakhla`, `wujha`, `rcm`). Never invent a palette. Warn the user
  if the platform's palette has `status: "placeholder"`.
- **Arabic RTL:** wrap Arabic scenes in `<AbsoluteFill style={{ direction: 'rtl' }}>`, load the
  Arabic font with `@remotion/google-fonts` (e.g. IBM Plex Sans Arabic) and wait for it before
  rendering. Word-by-word caption animations must split on Arabic words, not characters, so
  letters stay joined.
- **Formats:** Instagram Reels/Stories 1080x1920 @ 30fps; feed 1080x1350; YouTube/LinkedIn
  1920x1080. Define one `<Composition>` per format and share scene components.
- **Languages:** produce `ar` first; `en` / `es` variants reuse the same composition with
  `inputProps={{ locale }}` and `dir` derived from the locale.
- **Rendering:** render locally with `npx remotion render <CompositionId> out/<name>.mp4`. Do not
  commit rendered videos or API keys for any cloud rendering service.
