#!/usr/bin/env bash
# Nebras: connect mcp-image and Playwright MCP to Claude Code (macOS / Linux / WSL).
# Usage: export GEMINI_API_KEY=...   then   bash setup.sh
set -euo pipefail
: "${GEMINI_API_KEY:?Set GEMINI_API_KEY first (never commit it)}"
IMAGE_DIR="$(pwd)/assets/source"
mkdir -p "$IMAGE_DIR"
claude mcp add mcp-image --scope user \
  --env GEMINI_API_KEY="$GEMINI_API_KEY" \
  --env IMAGE_OUTPUT_DIR="$IMAGE_DIR" \
  --env IMAGE_QUALITY=balanced \
  -- npx -y mcp-image
claude mcp add playwright --scope user -- npx @playwright/mcp@latest
claude mcp list
