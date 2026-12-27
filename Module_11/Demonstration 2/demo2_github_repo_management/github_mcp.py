from __future__ import annotations

import os

from langchain_mcp_adapters.client import MultiServerMCPClient

REMOTE_URL = "https://api.githubcopilot.com/mcp/"
DEFAULT_TOOLSETS = "repos,issues,pull_requests"


def _require_pat() -> str:
    pat = os.getenv("GITHUB_PERSONAL_ACCESS_TOKEN")
    if not pat:
        raise RuntimeError(
            "GITHUB_PERSONAL_ACCESS_TOKEN is not set. Create a fine-grained PAT "
            "at https://github.com/settings/personal-access-tokens and add it to "
            "your .env file."
        )
    return pat


def build_client() -> MultiServerMCPClient:
    pat = _require_pat()
    mode = os.getenv("GITHUB_MCP_MODE", "remote").lower()
    toolsets = os.getenv("GITHUB_TOOLSETS", DEFAULT_TOOLSETS)
    read_only = os.getenv("GITHUB_READ_ONLY", "1")  # safe default: read-only

    if mode == "docker":
        # Local Docker container over stdio. Docker must be installed + running.
        args = [
            "run", "-i", "--rm",
            "-e", "GITHUB_PERSONAL_ACCESS_TOKEN",
            "-e", "GITHUB_TOOLSETS",
            "-e", "GITHUB_READ_ONLY",
            "ghcr.io/github/github-mcp-server",
        ]
        return MultiServerMCPClient(
            {
                "github": {
                    "command": "docker",
                    "args": args,
                    "transport": "stdio",
                    "env": {
                        "GITHUB_PERSONAL_ACCESS_TOKEN": pat,
                        "GITHUB_TOOLSETS": toolsets,
                        "GITHUB_READ_ONLY": read_only,
                    },
                }
            }
        )

    # Default: remote hosted server over streamable HTTP.
    headers = {
        "Authorization": f"Bearer {pat}",
        # The remote server reads the enabled toolsets from this header.
        "X-MCP-Toolsets": toolsets,
    }
    if read_only in ("1", "true", "True"):
        headers["X-MCP-Readonly"] = "true"

    return MultiServerMCPClient(
        {
            "github": {
                "url": REMOTE_URL,
                "transport": "streamable_http",
                "headers": headers,
            }
        }
    )


def describe_config() -> str:
    mode = os.getenv("GITHUB_MCP_MODE", "remote").lower()
    toolsets = os.getenv("GITHUB_TOOLSETS", DEFAULT_TOOLSETS)
    ro = os.getenv("GITHUB_READ_ONLY", "1") in ("1", "true", "True")
    where = REMOTE_URL if mode != "docker" else "ghcr.io/github/github-mcp-server (Docker)"
    return f"mode={mode} · {where} · toolsets=[{toolsets}] · read_only={ro}"
