---
name: nano-banana-web-workflow
description: Use when building a product or landing website whose visuals are AI-generated (Nano Banana / Gemini image models via the mcp-image MCP server), then built with Claude Code and tested with Playwright MCP. Covers asset generation, transparent cutouts, the build, browser testing, and a screenshot-to-video demo.
license: Proprietary (Nebras). Internal use only. Links to third-party tools; see references/links.md for their terms.
---

# Nano Banana → Website → Playwright workflow

An end-to-end recipe: generate the visual assets, cut them out cleanly, build the site around
them, then open it in a real browser to test and capture it. It needs two MCP servers:
`mcp-image` (image generation and editing) and `playwright` (browser control). Setup is in
[mcp/README.md](mcp/README.md).

Pair this skill with:
- `nebras-brand` whenever the site belongs to a Nebras platform. Its tokens win over any palette
  an image or prompt library suggests.
- `frontend-design` (Anthropic) or `impeccable` for the visual direction and layout.

How this fits each Nebras platform, the client service, and the n8n agents (Nova and the
team): [references/nebras-integration.md](references/nebras-integration.md).

## 0. Check the tools are connected

Run `/mcp` in Claude Code. Both `mcp-image` and `playwright` must show as connected. If
`mcp-image` is missing, the API key is not set: stop and ask the user, never invent or hardcode a key.

## 1. Plan before generating (Plan Mode)

Enter Plan Mode (Shift+Tab twice) and write a short plan the user approves:

1. Platform and brand (which `nebras-brand` palette), audience, language (Arabic RTL first,
   Spanish/English if asked).
2. The asset list: every image the page needs, with its role (hero, product, background,
   icon), aspect ratio, size (1K/2K/4K) and whether it needs a transparent background.
3. The page sections and the interaction (for example: one product per variant, and the
   page colors and motion change when a variant is selected).
4. Output folders: `assets/source/` (raw generations), `assets/cutout/` (transparent masters),
   `public/img/` (resized copies the site uses).

For large builds, split work across subagents (one for assets, one for the build, one for
testing) only when the user asks for it.

## 2. Generate the assets with `mcp-image`

Call the `generate_image` tool once per asset. Useful options: `aspectRatio`, `imageSize`,
`quality` (`fast` for drafts, `quality` for finals), `transparentBackground` (Gemini and
OpenAI only), `inputImagePaths` to edit an existing image, and `fileName`.

Prompt pattern for a product cutout (adapt the subject):

```text
A single [subject], centered, studio product shot, soft key light from the upper left.
The subject is fully opaque. Everything outside its outline is fully transparent.
Generous empty padding around it. No checkerboard, no background scene, no text,
no cast shadow. 1:1, 2K, PNG with transparent background.
```

For consistency across a series (for example six flavors of one can), generate the first one,
then pass it in `inputImagePaths` and ask for the same object with only the label color and
flavor art changed.

Keep any Arabic text out of generated images. Put text in HTML so it stays sharp, RTL-correct
and editable.

Prompt ideas: see the prompt libraries in [references/links.md](references/links.md). Adapt
them; do not paste copyrighted brand names or logos of other companies into prompts.

## 3. Clean cutouts

Check every transparent asset before using it:

- Place it over navy, white and mid-gray. A flat white rectangle means transparency was lost.
- The subject must be opaque inside; only the background and real openings are transparent.
- Zoom on the edges for white fringes. To fix, re-prompt for an opaque subject first, then
  refine only the outer edge; keep the silhouette size.
- Add drop shadows in CSS, not in the image.
- Keep three files per asset: the untouched source, the transparent master, and resized copies.
  Recheck edges after resizing.

`scripts/check_transparency.py` reports, for each PNG in a folder, whether it has an alpha
channel, the share of transparent pixels, and the share of light, semi-transparent edge
pixels (a sign of a white fringe).

## 4. Build the site

- Next.js is the Nebras default; a single static HTML file is fine for a demo.
- Set `dir="rtl"` and `lang="ar"` on Arabic pages; use logical CSS properties
  (`margin-inline-start`, not `margin-left`).
- Use the `nebras-brand` tokens as CSS variables, and switch a `data-variant` attribute to change
  the per-variant accent colors and motion.
- Serve images as WebP/AVIF with `width`/`height` set, lazy-load below the fold.
- Respect `prefers-reduced-motion`.
- Fonts: Fontshare fonts are Latin-only. For Arabic use an Arabic family (for example IBM Plex
  Sans Arabic, Tajawal or Cairo from Google Fonts) and pair it with the Latin font.

## 5. Test with Playwright MCP

Start the dev server, then ask Claude to use the `playwright` tools to:

1. Open the page at desktop (1440×900) and mobile (390×844) sizes.
2. Click every variant, button and link; confirm the colors and images change and nothing
   overlaps or overflows.
3. Read the browser console and network requests; fix errors and 404s.
4. Take a screenshot per state into `artifacts/screens/`.

Fix what one pass shows before taking the next round of screenshots.

## 6. Optional: a motion demo video

Playwright's `page.screenshot()` can capture frames in a loop while the page animates. Then
join the frames with ffmpeg:

```bash
ffmpeg -framerate 30 -i artifacts/frames/%04d.png -c:v libx264 -pix_fmt yuv420p demo.mp4
```

`scripts/capture_frames.mjs` is a ready script for this. For a produced video with titles, use
the `remotion-video` skill instead (note the Remotion license rule in that skill).

## 7. Save what worked

When a run produces a good result, add the prompts and the variant settings to the project's
`DESIGN.md` so the next site starts from them.
