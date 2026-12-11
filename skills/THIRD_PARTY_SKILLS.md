# Third-party skills in this folder

| Skill             | Upstream                                                   | Commit    | License    | Notes |
| ----------------- | ---------------------------------------------------------- | --------- | ---------- | ----- |
| `impeccable`      | https://github.com/pbakaus/impeccable (`.claude/skills/impeccable`) | `bc91dce` | Apache-2.0 | Copied unmodified. `LICENSE` and `NOTICE.md` kept beside it. |
| `ui-ux-pro-max`   | https://github.com/nextlevelbuilder/ui-ux-pro-max-skill (`.claude/skills/ui-ux-pro-max`) | `95b29e8` | MIT | Copied unmodified. `LICENSE` kept beside it. |
| `frontend-design` | https://github.com/anthropics/skills (`skills/frontend-design`) | `c82f95b` | Apache-2.0 | Copied unmodified. `LICENSE.txt` kept beside it. |
| `remotion-video`  | Wrapper only. Points to https://github.com/remotion-dev/skills | n/a | Nebras (wrapper text) | Upstream Remotion skills are **not** vendored: that repo has no license file. Install them with `npx skills add remotion-dev/skills`. |

`nebras-brand` and `nano-banana-web-workflow` are original Nebras content. The workflow skill only
links to the prompt libraries and design galleries it mentions (see its `references/links.md`);
none of their content is copied here.

To update a vendored skill, re-copy the folder from the upstream commit you want and update the
commit column above.
