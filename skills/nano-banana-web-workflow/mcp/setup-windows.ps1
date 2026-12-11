# Nebras: connect mcp-image and Playwright MCP to Claude Code on Windows (PowerShell).
# The key is read from your environment; it is never written into this script or any repo file.
#
# 1) Once, store the key for your Windows user (open a NEW terminal afterwards):
#      setx GEMINI_API_KEY "paste-your-key-here"
# 2) Run this script from the project folder:
#      powershell -ExecutionPolicy Bypass -File setup-windows.ps1

$ErrorActionPreference = "Stop"

if (-not $env:GEMINI_API_KEY) {
    Write-Error "GEMINI_API_KEY is not set. Run: setx GEMINI_API_KEY ""your-key"" and open a new terminal."
}

# Where generated images are saved (absolute path, as mcp-image requires).
$ImageDir = Join-Path (Get-Location) "assets\source"
New-Item -ItemType Directory -Force -Path $ImageDir | Out-Null

# --scope user makes both servers available in every project.
claude mcp add mcp-image --scope user `
  --env GEMINI_API_KEY=$env:GEMINI_API_KEY `
  --env IMAGE_OUTPUT_DIR=$ImageDir `
  --env IMAGE_QUALITY=balanced `
  -- npx -y mcp-image

claude mcp add playwright --scope user -- npx @playwright/mcp@latest

claude mcp list
