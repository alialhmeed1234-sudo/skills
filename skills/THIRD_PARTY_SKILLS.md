# Third-party skills in this folder

| Skill             | Upstream                                                   | Commit    | License    | Notes |
| ----------------- | ---------------------------------------------------------- | --------- | ---------- | ----- |
| `impeccable`      | https://github.com/pbakaus/impeccable (`.claude/skills/impeccable`) | `bc91dce` | Apache-2.0 | Copied unmodified. `LICENSE` and `NOTICE.md` kept beside it. |
| `ui-ux-pro-max`   | https://github.com/nextlevelbuilder/ui-ux-pro-max-skill (`.claude/skills/ui-ux-pro-max`) | `95b29e8` | MIT | Copied unmodified. `LICENSE` kept beside it. |
| `remotion-video`  | Wrapper only. Points to https://github.com/remotion-dev/skills | n/a | Nebras (wrapper text) | Upstream Remotion skills are **not** vendored: that repo has no license file. Install them with `npx skills add remotion-dev/skills`. |

`nebras-brand` is original Nebras content.

To update a vendored skill, re-copy the folder from the upstream commit you want and update the
commit column above.
