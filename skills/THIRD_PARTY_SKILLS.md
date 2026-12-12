# Third-party skills in this folder

| Skill             | Upstream                                                   | Commit    | License    | Notes |
| ----------------- | ---------------------------------------------------------- | --------- | ---------- | ----- |
| `impeccable`      | https://github.com/pbakaus/impeccable (`.claude/skills/impeccable`) | `bc91dce` | Apache-2.0 | Copied unmodified. `LICENSE` and `NOTICE.md` kept beside it. |
| `ui-ux-pro-max`   | https://github.com/nextlevelbuilder/ui-ux-pro-max-skill (`.claude/skills/ui-ux-pro-max`) | `95b29e8` | MIT | Copied unmodified. `LICENSE` kept beside it. |
| `frontend-design` | https://github.com/anthropics/skills (`skills/frontend-design`) | `c82f95b` | Apache-2.0 | Copied unmodified. `LICENSE.txt` kept beside it. |
| `pdf` | https://github.com/anthropics/skills (`skills/pdf`) | `c82f95b` | Apache-2.0 | Copied unmodified. `LICENSE.txt` kept beside it. Document skill: invoices, quotes, PDF reports. |
| `pptx` | https://github.com/anthropics/skills (`skills/pptx`) | `c82f95b` | Apache-2.0 | Copied unmodified. `LICENSE.txt` kept beside it. Document skill: decks, training kits. |
| `xlsx` | https://github.com/anthropics/skills (`skills/xlsx`) | `c82f95b` | Apache-2.0 | Copied unmodified. `LICENSE.txt` kept beside it. Document skill: spreadsheets, subscription logs. |
| `docx` | https://github.com/anthropics/skills (`skills/docx`) | `c82f95b` | Apache-2.0 | Copied unmodified. `LICENSE.txt` kept beside it. Document skill: contracts, guides. |
| `remotion-video`  | Wrapper only. Points to https://github.com/remotion-dev/skills | n/a | Nebras (wrapper text) | Upstream Remotion skills are **not** vendored: that repo has no license file. Install them with `npx skills add remotion-dev/skills`. |

`nebras-brand`, `nano-banana-web-workflow`, `nebras-design-studio` and `opportunity-radar` are original Nebras content.
`nebras-design-studio` is inspired by the public docs of UI/UX Pro Max, Impeccable, React Bits (MIT + Commons Clause)
and Motion (MIT) but copies no text or code from them; its SKILL.md lists the sources and the React Bits resale limit. The workflow skill only
links to the prompt libraries and design galleries it mentions (see its `references/links.md`);
none of their content is copied here.

To update a vendored skill, re-copy the folder from the upstream commit you want and update the
commit column above.

License note (checked 2026-12-12): anthropics/skills at `c82f95b` ships `pdf`, `pptx`, `xlsx` and `docx` with an
Apache-2.0 `LICENSE.txt` each, and its README says they are open source (Apache 2.0). Earlier upstream versions of
these four were source-available only; re-check `LICENSE.txt` whenever you update them.
