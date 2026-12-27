from __future__ import annotations

import os
import shutil

from langchain_mcp_adapters.client import MultiServerMCPClient


def build_client() -> MultiServerMCPClient:
    """Create the Playwright MCP client configuration."""

    headless = os.getenv("PLAYWRIGHT_HEADLESS", "1") == "1"
    browser = os.getenv("PLAYWRIGHT_BROWSER", "chromium")

    args = [
        "-y",
        "@playwright/mcp@latest",
        "--browser",
        browser,
        "--isolated",
    ]

    if headless:
        args.append("--headless")

    npx_path = shutil.which("npx")
    if not npx_path:
        raise FileNotFoundError(
            "npx was not found. Install Node.js 18 or newer and verify with: npx --version"
        )

    if os.name == "nt":
        cmd_path = shutil.which("cmd") or "cmd"
        command = cmd_path
        args = ["/c", "npx", *args]
    else:
        command = npx_path

    return MultiServerMCPClient(
        {
            "playwright": {
                "transport": "stdio",
                "command": command,
                "args": args,
            }
        }
    )


def describe_config() -> str:
    """Return a readable summary of the Playwright configuration."""

    headless = os.getenv("PLAYWRIGHT_HEADLESS", "1") == "1"
    browser = os.getenv("PLAYWRIGHT_BROWSER", "chromium")

    return (
        f"@playwright/mcp · browser={browser} · "
        f"headless={headless} · isolated"
    )