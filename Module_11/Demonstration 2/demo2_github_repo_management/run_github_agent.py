from __future__ import annotations

import argparse
import asyncio
import os

from dotenv import load_dotenv

from github_mcp import build_client, describe_config
from llm import active_provider, build_llm

load_dotenv()

REPO = os.getenv("GITHUB_REPO", "octocat/Hello-World")

DEFAULT_TASK = (
    f"Look at the GitHub repository '{REPO}'. List the open issues, then give me "
    "a short triage summary: group them by likely theme, flag anything that looks "
    "like a bug versus a feature request, and suggest which 3 to prioritise. Do "
    "not modify anything — read only."
)

SYSTEM_PROMPT = (
    "You are a repository maintainer's assistant working through the GitHub MCP "
    "server. Always resolve the owner and repo name from the user's request. "
    "Prefer read tools (list/get/search) unless the user explicitly asks you to "
    "create or modify something. When you create an issue or comment, echo back "
    "the resulting URL so the user can verify it."
)


async def run(task: str) -> None:
    print(f"LLM provider : {active_provider()}")
    print(f"GitHub MCP   : {describe_config()}")
    print(f"Target repo  : {REPO}\n")

    client = build_client()
    tools = await client.get_tools()
    print(f"Loaded {len(tools)} GitHub MCP tools. Examples:")
    print("  " + ", ".join(t.name for t in tools[:12]) + (" ..." if len(tools) > 12 else "") + "\n")

    from langchain.agents import create_agent

    agent = create_agent(build_llm(), tools, system_prompt=SYSTEM_PROMPT)
    print("Running agent...\n")
    result = await agent.ainvoke({"messages": [{"role": "user", "content": task}]})

    final = result["messages"][-1]
    print("=" * 70)
    print("AGENT RESPONSE")
    print("=" * 70)
    print(getattr(final, "content", final))


def main() -> None:
    parser = argparse.ArgumentParser(description="GitHub repo management via MCP")
    parser.add_argument("task", nargs="?", default=DEFAULT_TASK)
    args = parser.parse_args()
    asyncio.run(run(args.task))


if __name__ == "__main__":
    main()
