---
name: short-video
description: Use when writing short-form video ideas, scripts and storyboards (Instagram Reels, YouTube Shorts, TikTok, Snapchat) for any Nebras platform, including daily marketing ideas, Arabic/Spanish educational micro-lessons, physiotherapy and rehabilitation awareness reels (spine, nerves, injuries, safe exercise) with animation prompts, and Nebras service promos. Arabic-first with English and Spanish versions, per-platform brand palettes, scene-by-scene storyboard output.
---

# Short Video Scripts & Storyboards (الفيديوهات القصيرة)

This skill turns a goal ("promote Smart Growth", "teach 5 Arabic greetings to Spanish speakers")
into ready-to-shoot short videos: an idea, a timed script, a scene-by-scene storyboard, on-screen
text, caption and cover text. It produces **plans and copy only**. Rendering is done by a person
with a phone/editor (CapCut, Canva, Premiere) or with code via `skills/remotion-video`.

Used by `sadan-designer` (marketing and visual storyboards) and `majd-edtech` (educational clips).

## 1. Before writing: collect the brief

| Field | Values / notes |
| --- | --- |
| Platform (brand) | core, academy, playforge, nakhla, wujha, rcm (see tokens.json) |
| Goal | awareness · lead (DM/WhatsApp) · education · trust/behind-the-scenes |
| Audience | individuals / businesses / learners (Spanish speakers learning Arabic, kids, parents) |
| Language | `ar` default; also `en`, `es` versions when asked |
| Length | 15 s, 30 s (default) or 45–60 s |
| Channel | Reels, Shorts, TikTok, Snapchat (all 9:16) |
| CTA | one action only: "اكتب (دليل) على واتساب", "احجز تجربة", "تابع للجزء 2" |

If a field is missing, choose the sensible default and state it at the top of the output.

## 2. Technical frame (all channels)

- Vertical **9:16, 1080×1920**, 30 fps. Design so it also survives a 4:5 crop in the feed.
- Keep text and faces inside a central safe area: leave roughly the top 12% and bottom 20% free
  (usernames, captions and buttons cover them), and keep a margin on the side where the platform
  places its icons.
- **Burned-in captions** on every spoken line (many people watch muted). Arabic captions are RTL,
  max ~6 words per line, 2 lines max, font IBM Plex Sans Arabic / Tajawal, bold, high contrast.
- First frame must work as the cover: short title (≤ 5 words) on the platform's primary color.

## 3. Script structure (the 4 beats)

1. **Hook (0–3 s):** a concrete problem, question or surprising visual. No logo intro.
2. **Value (3–20 s):** one idea only, shown not told (screen recording, before/after, demo).
3. **Proof (optional):** a real example you are allowed to show. Never invented numbers or reviews.
4. **CTA (last 3–5 s):** one action, spoken and on screen.

Good Arabic hooks are short and specific: "ردّك المتأخر على واتساب يضيّع عليك عملاء؟"،
"3 كلمات عربية يحتاجها كل إسباني في أول يوم بالرياض". Avoid clickbait you cannot deliver.

## 4. Output format (always this order)

```
## <Title> · <platform> · <length> · <lang>
Goal: … | Audience: … | CTA: …
Hook options (3): …
### Storyboard
| # | Time | Shot / visual | On-screen text | Voice-over | Sound/SFX | Color token |
### Caption (≤ 2 lines + 3–5 hashtags)
### Cover text
### EN / ES versions (adapted, not literal) — only if requested
### Production notes (assets needed, who appears, music licence, AI-generated parts)
```

Full templates and a worked example: `references/templates.md`.

## 5. Brand per platform

Read `skills/nebras-brand/references/tokens.json`. One platform per video; never mix two palettes.

| Platform | Use in video |
| --- | --- |
| core منظومة نبراس | petrol `#0F4C5C` backgrounds, saffron `#F4B740` highlights, lantern motif |
| academy | `#10B981` (still unconfirmed by Ali: mark drafts "colors to confirm") |
| playforge | `#0F172A` base, `#06B6D4` / `#8B5CF6` neon accents, game footage |
| nakhla نخلة تك | `#14532D` / `#22C55E`, amber `#D97706` for numbers on dashboards |
| wujha وجهة | `#0369A1` / `#0EA5E9`, sand gold `#F59E0B` for places and experiences |
| rcm | `#1E3A8A` / `#2563EB`, `#10B981` for "approved" states; business audience only |

In the storyboard's "Color token" column write the token name (`primary`, `accent` …), not hex.

## 6. Three languages

- Arabic first (`ar`, RTL). English and Spanish are **adaptations**: rewrite the hook for that
  audience, keep prices and package names identical to `nebras-web/public/config/offers.js`.
- Spanish is the main second language for Academy (teaching Arabic to Spanish speakers):
  show Arabic word + simple transliteration + Spanish meaning, e.g. `مرحبا · marḥaban · hola`.

## 7. Educational clips (majd-edtech)

- One measurable learning objective per clip ("the viewer can say 3 greetings").
- Pattern: hook question → model (say it slowly, twice) → practise (pause/repeat prompt) →
  quick check ("which one means 'thank you'?") → CTA to the next part or a free trial.
- Kids/Play Forge: show real gameplay, no fake "level complete" screens.
- Health topics are educational only, never diagnosis or treatment advice. Physiotherapy and
  rehabilitation clips follow section 10.

## 8. Daily ideas mode

When asked for daily ideas: give **3 ideas** per day, each with platform, pillar, hook, one-line
concept and CTA. Rotate pillars so the week is balanced:
`tip / how-to` · `demo of a Nebras product` · `behind the scenes` · `question from a client`
· `micro-lesson` (academy) · `myth vs fact`.

## 9. Rules (from CLAUDE.md, do not break)

- No invented statistics, results, testimonials, client logos or before/after you do not have.
- No real people, voices or faces without their consent; no patient content.
- Music: only the platform's in-app licensed library or royalty-free tracks with the licence noted.
- Label AI-generated images/voices as each platform's AI-content rules require.
- Remotion for client or paid work needs a Company License (see `skills/remotion-video`).
- Drafts only: nothing is posted to any account without `abdulaziz-qa` review and Ali's approval.

## 10. Physiotherapy & rehabilitation awareness track

For reels that explain spine and nerve conditions, common injuries, posture myths and safe
general exercise, and for Nebras promos aimed at clinics, read `references/physio-rehab.md`.
It adds blocking content rules (general education only, no diagnosis, no cure promises, a cited
source for each medical claim, red flags, trilingual disclaimer, no patient data), a fixed
anatomy colour code, a 6-beat structure, a topic bank, animation-prompt templates and a worked
example. Every clip in this track must pass `abdulaziz-qa` rule 9 (scientific and professional
review) before Ali approves it.
