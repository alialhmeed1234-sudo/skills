# Connecting mcp-image and Playwright MCP to Claude Code

Install commands checked against each project's README on 2026-12-11.

## What you need

- Node.js 22 or later (`node -v`). mcp-image requires it.
- Claude Code CLI (`claude --version`).
- A Gemini API key from https://aistudio.google.com/apikey for mcp-image. Image generation is
  billed by Google. Playwright MCP needs no key.

**Never commit an API key.** Keys live in your environment or in Claude Code's own user config
(`~/.claude.json`), never in this repo.

## Option A: one command each (recommended)

Windows (PowerShell): set the key once with `setx GEMINI_API_KEY "your-key"`, open a new
terminal, then run [`setup-windows.ps1`](setup-windows.ps1).

macOS / Linux / WSL: `export GEMINI_API_KEY=your-key` then `bash setup.sh`.

Both scripts run the upstream commands:

```bash
claude mcp add mcp-image --scope user --env GEMINI_API_KEY=$GEMINI_API_KEY --env IMAGE_OUTPUT_DIR=/absolute/path/to/images -- npx -y mcp-image
claude mcp add playwright --scope user -- npx @playwright/mcp@latest
```

## Option B: project `.mcp.json`

Copy [`mcp.json.example`](mcp.json.example) to `.mcp.json` at the root of a website project.
It reads the key with `${GEMINI_API_KEY}`, so the file itself holds no secret and can be
committed. Set `GEMINI_API_KEY` and `IMAGE_OUTPUT_DIR` (an absolute path) in your environment.
Claude Code asks you to approve project servers the first time.

## Check it works

1. Restart Claude Code and run `/mcp`. Both `mcp-image` and `playwright` should be connected.
2. Ask: "Generate a product photo of a ceramic coffee mug on a wooden desk." The file appears in
   `IMAGE_OUTPUT_DIR`.
3. Ask: "Open https://example.com with Playwright and take a screenshot."

## Options worth knowing

| Server | Setting | Use |
| ------ | ------- | --- |
| mcp-image | `IMAGE_QUALITY` = `fast` / `balanced` / `quality` | Cost vs detail. `fast` is the upstream default. |
| mcp-image | `IMAGE_PROVIDER` = `gemini` / `openai` / `seedream` | Switch provider (needs that provider's key). |
| mcp-image | `SKIP_PROMPT_ENHANCEMENT=true` | Send your prompt unchanged. |
| playwright | `--headless` | No visible browser window. |
| playwright | `--isolated` | Profile kept in memory; needed when two clients run at once. |
| playwright | `--caps vision,pdf` | Coordinate clicks and PDF export. |

## Troubleshooting

- `mcp-image` not connected: the key is missing in the environment Claude Code was started from.
  Open a new terminal after `setx`.
- On native Windows, if a server shows "Connection closed", remove it and add it again with
  `cmd /c` before `npx`, for example: `claude mcp add playwright --scope user -- cmd /c npx @playwright/mcp@latest`.
- First Playwright run downloads a browser; let it finish.
