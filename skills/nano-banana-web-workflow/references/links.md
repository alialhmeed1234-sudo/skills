# Reference links

Checked 2026-12-11. These are links only. Nothing from these sites is copied into this repo.
Check each site's current terms before using its material in paid client work.

## Connect the tools

| Tool | What it is | Link | Notes |
| ---- | ---------- | ---- | ----- |
| mcp-image | MCP server that generates and edits images with Gemini (Nano Banana), OpenAI or Seedream | https://github.com/shinpr/mcp-image | MIT. Needs Node.js 22+ and one provider API key. Setup in `../mcp/README.md`. |
| Playwright MCP | Microsoft's MCP server for driving a real browser | https://github.com/microsoft/playwright-mcp | Apache-2.0. |
| MCP in Claude Code | Official guide: scopes, `.mcp.json`, env vars | https://code.claude.com/docs/en/mcp | |
| Nano Banana 3 API walkthrough | Product shot, mask edit, transparent PNG, layered SVG, layer split, upscale | https://dev.to/aihubmix/nano-banana-3-api-transparent-png-mask-edits-layered-svg-and-upscaling-in-six-requests-2pbp | Uses the AIHubMix gateway, not Google's API directly. |
| Nano Banana 3 | Google DeepMind model page | https://deepmind.google/models/nano-banana/nano-banana-3/ | API use is billed. |

## Generate visuals

| Resource | What it is | Link | Notes |
| -------- | ---------- | ---- | ----- |
| Awesome Nano Banana Pro | Curated prompts and examples | https://github.com/ZeroLu/awesome-nanobanana-pro | Read and adapt; not vendored. |
| YouMind prompt library | 10,000+ prompts with previews | https://github.com/YouMind-OpenLab/awesome-nano-banana-pro-prompts | Read and adapt; not vendored. |
| Clean cutouts guide | True transparent PNGs without white fringes | https://www.atlascloud.ai/blog/tips/nano-banana-3-transparent-background | Summarized in SKILL.md step 3. |

## Build the site

| Resource | What it is | Link | Notes |
| -------- | ---------- | ---- | ----- |
| Frontend Design skill | Anthropic's design skill | https://github.com/anthropics/skills/tree/main/skills/frontend-design | Vendored in `skills/frontend-design` (Apache-2.0). |
| Common workflows | Plan Mode and step-by-step edits | https://code.claude.com/docs/en/common-workflows | |
| Subagents | Split work across specialised agents | https://code.claude.com/docs/en/sub-agents | |
| Skills | Save a workflow as a reusable skill | https://code.claude.com/docs/en/skills | |

## Design inspiration

| Resource | What it is | Link | Notes |
| -------- | ---------- | ---- | ----- |
| MotionSites | 1,000+ prompts for cinematic, 3D-style scroll sites, made to paste into Claude Code | https://motionsites.ai | Paid ("Go Unlimited" plan); confirm price at sign-up. |
| MotionSites Studio | Browser tool to tweak a site's brand, text and images with AI | https://studio.motionsites.ai | Same vendor; could not confirm pricing. |
| CTA Gallery | Curated call-to-action, pricing and sign-up sections | https://cta.gallery | Free to browse. Inspiration only. |
| Footer Design | Gallery of website footers by style | https://footer.design | By NOOON Studio. Inspiration only. |
| 60fps | Micro-interactions and motion examples from real apps | https://60fps.design | Free options. Inspiration only. |
| Fontshare | 100+ fonts by Indian Type Foundry | https://www.fontshare.com | Free for personal and commercial use under the ITF EULA (not open source). Latin only: pair with an Arabic font for RTL pages. |

"Inspiration only" means: study layout and motion ideas, do not copy another site's design,
copy or assets.

## Testing and output

| Resource | Link |
| -------- | ---- |
| Playwright screenshots | https://playwright.dev/docs/screenshots |
