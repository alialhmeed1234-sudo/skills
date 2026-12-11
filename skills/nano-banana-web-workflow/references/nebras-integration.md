# Using this workflow across Nebras

How the image → website → test workflow plugs into the Nebras platforms, the client service,
and the n8n agents. Brand tokens always come from `skills/nebras-brand/references/tokens.json`.

## 1. Per platform

Each platform keeps its own palette; set the palette in every image prompt as well as in CSS
(for example: "accent lighting in #06B6D4 and #8B5CF6 on a #0F172A background").

| Platform (`data-platform`) | Typical generated assets | Page idea |
| -------------------------- | ------------------------ | --------- |
| `academy` أكاديمية نبراس | Course cover art, healthcare training scenes (no real patient faces, no clinical claims), certificate mockups | Course catalogue where each track recolors the page |
| `playforge` Play Forge | Game key art, character and item cutouts, Phaser.js sprite sheets (generate on a transparent background) | Game landing page with a playable teaser |
| `nakhla` نخلة تك | Palm-waste product shots (compost, fibre boards), before/after farm scenes | Product line page, one product per variant |
| `wujha` وجهة | Destination and experience visuals, map-style illustrations | Experience picker where the scene and colors change per destination |
| `rcm` Nebras RCM | Clean B2B illustrations and dashboard mockups (no patient data, ever) | Service page for clinics and hospitals with a pricing/CTA section |

Every page: Arabic RTL first, Spanish when the platform targets Spanish-speaking clients, and
Tamara / local payments on pricing sections as described in `nebras-brand/references/payments.md`.

## 2. As a client service

The workflow can be sold as a package (landing page + product visuals) through the usual
channels, including رائد as an ordering channel.

Delivery checklist for a client:

1. Brief: business, audience, products/variants, language(s), brand colors and logo (supplied by
   the client; never generate another company's logo).
2. Asset set: transparent masters + web-sized copies, passing `scripts/check_transparency.py`.
3. Site: RTL-correct, mobile and desktop tested with Playwright, screenshots attached.
4. Optional demo video (frames + ffmpeg, or Remotion: a paid client job needs Remotion's Company
   License).
5. Hand-over note listing third-party terms: Google's terms for generated images, font licenses
   (Fontshare = ITF EULA; Arabic fonts from Google Fonts = OFL), and that inspiration galleries
   were used for ideas only.

Image generation is billed per use on the Nebras Gemini key; price it into the package.

## 3. For the agents (Nova and the team)

Roles (confirmed by Ali, 2026-12-11):

| Agent | Role in this workflow |
| ----- | --------------------- |
| نوفا (Nova) | Collects the client's design brief in `customer_onboarding` mode and hands it to Sadan. In `executive_assistant` mode Ali can ask Nova for assets or a page directly. |
| سدن (Sadan) | Owns design, visual identity, and image/visual generation for clients. Turns the brief into the asset list and the build request. |
| عبدالعزيز (Abdulaziz) | Quality gate: checks platform brand compliance (tokens, RTL, no other brands' logos, transparency check, Playwright screenshots) before final delivery. Nothing reaches the client without his pass. |

The n8n agents cannot call Claude Code's MCP servers directly. Two ways to connect them:

**A. Brief in, site out (recommended to start).** Nova collects the brief above. Sadan writes it
as `briefs/<client>-<date>.md` into the AgentSandbox through the local runner (`write_file`).
Claude Code, opened in that folder with this skill, `nebras-brand`, `mcp-image` and
`playwright` connected, builds from the brief and writes the assets and screenshots back next
to it. Abdulaziz reviews them against `nebras-brand` and returns pass / fix notes; Ali signs
off before anything reaches the client.

**B. Images straight from n8n.** For social posts or quick visuals, an n8n HTTP Request node can
call the Gemini image API directly (Sadan's flow), reusing the Gemini key already stored in
n8n / Render as `GEMINI_API_KEY` or `GOOGLE_API_KEY` (never in a workflow JSON that is exported
or committed). Abdulaziz runs the same transparency and brand checks before it is posted.

Guardrails for every agent: no patient data or faces in prompts, no other brands' logos, no
API keys in messages or files, and a human review before anything goes to a client.
