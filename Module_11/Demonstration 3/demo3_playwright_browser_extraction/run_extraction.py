from __future__ import annotations

import argparse
import asyncio
import json
import os

from dotenv import load_dotenv
from langchain_mcp_adapters.tools import load_mcp_tools

from llm import active_provider, build_llm
from playwright_mcp import build_client, describe_config
from schemas import CatalogSnapshot

load_dotenv()

DEFAULT_URL = os.getenv(
    "TARGET_URL",
    "https://books.toscrape.com/",
)

SYSTEM_PROMPT = (
    "You are a web data-extraction agent for ShopEase competitive research. "
    "Use browser_navigate once to open the supplied page. Then use "
    "browser_snapshot to inspect the same browser page. Extract every product "
    "tile visible on that single page. For each product, capture its title, "
    "price as a number without the currency symbol, availability text, and "
    "star rating if shown. Do not follow pagination. Do not open individual "
    "product pages. Return the result in the required structured format. "
    "Set product_count to the number of products captured and source_url to "
    "the supplied URL. If the page is already open, do not navigate again."
)


def build_task(url: str) -> str:
    """Create the extraction instruction for the agent."""

    return (
        f"Extract the product catalogue from this page: {url}\n"
        "Capture the title, numeric price, availability, and rating for every "
        "product tile visible on the page. Navigate only once and then inspect "
        "the same open page."
    )


async def run(url: str) -> None:
    """Run the extraction using one persistent Playwright MCP session."""

    print(f"LLM provider : {active_provider()}")
    print(f"Playwright   : {describe_config()}")
    print(f"Target URL   : {url}\n")

    client = build_client()

    # IMPORTANT:
    # Playwright is stateful, so all tool calls must use the same MCP session.
    async with client.session("playwright") as session:
        tools = await load_mcp_tools(session)

        print(f"Loaded {len(tools)} Playwright MCP tools. Examples:")
        print("  " + ", ".join(tool.name for tool in tools[:10]) + " ...\n")

        # On Groq free tier (8,000 TPM limit), trim to browser_navigate (which
        # already returns the page accessibility snapshot) so we don't double the
        # snapshot inside message history and exceed the per-minute token cap.
        if active_provider().startswith("Groq"):
            core_names = {"browser_navigate"}
            tools = [t for t in tools if t.name in core_names]
            print(f"Groq TPM optimization: exposing {len(tools)} core tool:")
            print("  " + ", ".join(t.name for t in tools) + "\n")

        from langchain.agents import create_agent

        use_groq = active_provider().startswith("Groq")
        llm = build_llm()

        if use_groq:
            # New @playwright/mcp@latest saves the accessibility snapshot to a
            # .playwright-mcp/*.yml file instead of returning it inline, and Groq
            # free tier enforces an 8,000 TPM cap + forbids combining JSON mode
            # with tool calling. So drive Playwright MCP for navigate, read the
            # snapshot file it wrote, and parse into CatalogSnapshot with Groq.
            import re

            tool_map = {t.name: t for t in tools}
            print(f"Navigating via Playwright MCP -> {url}")
            nav_result = await tool_map["browser_navigate"].ainvoke({"url": url})
            nav_text = str(nav_result)

            snapshot_text = ""
            match = re.search(r"(\.playwright-mcp[\\/][^\s)]+\.yml)", nav_text)
            if match and os.path.exists(match.group(1)):
                with open(match.group(1), encoding="utf-8") as fh:
                    snapshot_text = fh.read()
                print(f"Read accessibility snapshot: {match.group(1)} ({len(snapshot_text)} chars)\n")
            else:
                snap_result = await tool_map["browser_snapshot"].ainvoke({})
                snapshot_text = str(snap_result)

            # Trim navigation/sidebar chrome if present so the prompt fits Groq's 8k TPM limit.
            if len(snapshot_text) > 14000:
                marker = snapshot_text.find("article")
                if marker == -1:
                    marker = snapshot_text.find("listitem")
                if marker > 0:
                    snapshot_text = snapshot_text[max(0, marker - 200) :]
                snapshot_text = snapshot_text[:14000]

            structured_llm = llm.with_structured_output(CatalogSnapshot)
            snapshot = await structured_llm.ainvoke(
                "Extract every product tile from this page accessibility snapshot into the "
                "CatalogSnapshot schema. Capture title, numeric price (no currency symbol), "
                "availability text, and rating if shown. Set product_count to the number of "
                f"products captured and source_url to '{url}'.\n\n{snapshot_text}"
            )
        else:
            agent = create_agent(
                model=llm,
                tools=tools,
                system_prompt=SYSTEM_PROMPT,
                response_format=CatalogSnapshot,
            )

            print("Extracting (the agent is driving a persistent browser)...")
            print("(the first call should be browser_navigate)\n")

            result = await asyncio.wait_for(
                agent.ainvoke(
                    {
                        "messages": [
                            {
                                "role": "user",
                                "content": build_task(url),
                            }
                        ]
                    },
                    config={
                        # Gives the agent enough steps for navigation,
                        # snapshot inspection and structured output.
                        "recursion_limit": 30,
                    },
                ),
                timeout=180,
            )

            snapshot = result.get("structured_response")

        print("=" * 70)
        print("STRUCTURED RESULT")
        print("=" * 70)

        if snapshot is not None:
            print(
                json.dumps(
                    snapshot.model_dump(),
                    indent=2,
                    ensure_ascii=False,
                )
            )

            print(
                f"\nCaptured {snapshot.product_count} products "
                f"from {snapshot.source_url}"
            )
        else:
            messages = result.get("messages", [])

            if messages:
                final_message = messages[-1]
                print(getattr(final_message, "content", final_message))
            else:
                print(result)


def main() -> None:
    """Read the optional URL argument and start the workflow."""

    parser = argparse.ArgumentParser(
        description="Playwright MCP browser extraction"
    )

    parser.add_argument(
        "url",
        nargs="?",
        default=DEFAULT_URL,
        help="Catalogue page to extract",
    )

    args = parser.parse_args()

    try:
        asyncio.run(run(args.url))

    except asyncio.TimeoutError:
        print(
            "\nThe extraction exceeded the 180-second timeout. "
            "Check whether the Playwright browser remained open."
        )

    except Exception as exc:
        print("\n" + "=" * 70)
        print("EXTRACTION FAILED")
        print("=" * 70)
        print(f"{type(exc).__name__}: {exc}")
        raise


if __name__ == "__main__":
    main()