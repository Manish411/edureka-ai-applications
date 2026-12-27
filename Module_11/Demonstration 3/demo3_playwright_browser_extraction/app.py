from __future__ import annotations

import asyncio
import os
from typing import Any

import pandas as pd
import streamlit as st
from dotenv import load_dotenv
from langchain_mcp_adapters.tools import load_mcp_tools

from llm import active_provider, build_llm
from playwright_mcp import build_client, describe_config
from run_extraction import SYSTEM_PROMPT, build_task
from schemas import CatalogSnapshot

load_dotenv()

DEFAULT_URL = os.getenv(
    "TARGET_URL",
    "https://books.toscrape.com/",
)

REQUEST_TIMEOUT_SECONDS = 180
RECURSION_LIMIT = 30


st.set_page_config(
    page_title="Playwright MCP Extractor",
    page_icon="🧭",
    layout="wide",
)

st.title("🧭 Structured Browser Extraction — Playwright MCP")
st.caption(
    "An agent drives a real browser, reads the page, "
    "and returns typed product records."
)


with st.sidebar:
    st.header("Environment")

    st.write(f"**LLM provider:** {active_provider()}")
    st.write(f"**Browser:** {describe_config()}")

    st.divider()

    st.markdown(
        "The default target is **books.toscrape.com**, a website created "
        "for scraping practice. Always review a website's robots.txt and "
        "terms before extracting real data."
    )


url = st.text_input(
    "Target URL",
    value=DEFAULT_URL,
    placeholder="https://example.com/",
)


async def run_agent(target_url: str) -> tuple[list[Any], dict[str, Any]]:
    """Run the extraction through one persistent Playwright MCP session."""

    client = build_client()

    # Playwright is stateful. Keeping one MCP session ensures that
    # browser_navigate and browser_snapshot use the same browser page.
    async with client.session("playwright") as session:
        tools = await load_mcp_tools(session)

        from langchain.agents import create_agent

        agent = create_agent(
            model=build_llm(),
            tools=tools,
            system_prompt=SYSTEM_PROMPT,
            response_format=CatalogSnapshot,
        )

        result = await asyncio.wait_for(
            agent.ainvoke(
                {
                    "messages": [
                        {
                            "role": "user",
                            "content": build_task(target_url),
                        }
                    ]
                },
                config={
                    "recursion_limit": RECURSION_LIMIT,
                },
            ),
            timeout=REQUEST_TIMEOUT_SECONDS,
        )

        return tools, result


def execute_agent(target_url: str) -> tuple[list[Any], dict[str, Any]]:
    """Create an event loop and execute the asynchronous agent."""

    return asyncio.run(run_agent(target_url))


if "extraction_result" not in st.session_state:
    st.session_state.extraction_result = None

if "tool_count" not in st.session_state:
    st.session_state.tool_count = 0

if "last_url" not in st.session_state:
    st.session_state.last_url = ""


if st.button(
    "Extract",
    type="primary",
    disabled=not url.strip(),
):
    target_url = url.strip()

    progress = st.status(
        "Starting Playwright MCP extraction...",
        expanded=True,
    )

    try:
        progress.write("Starting the persistent Playwright MCP session...")
        progress.write("Loading browser tools...")
        progress.write("Navigating to the target page...")
        progress.write("Extracting structured product records...")

        tools, result = execute_agent(target_url)

        st.session_state.extraction_result = result
        st.session_state.tool_count = len(tools)
        st.session_state.last_url = target_url

        progress.update(
            label="Extraction completed.",
            state="complete",
            expanded=False,
        )

    except asyncio.TimeoutError:
        progress.update(
            label="Extraction timed out.",
            state="error",
            expanded=True,
        )

        st.error(
            f"The extraction exceeded {REQUEST_TIMEOUT_SECONDS} seconds. "
            "Check whether the browser remained open and whether the "
            "target website responded correctly."
        )

        st.stop()

    except Exception as exc:
        progress.update(
            label="Extraction failed.",
            state="error",
            expanded=True,
        )

        st.error(f"{type(exc).__name__}: {exc}")

        if "GraphRecursionError" in type(exc).__name__:
            st.info(
                "The agent repeatedly called tools without reaching a final "
                "response. Confirm that all Playwright tool calls use the same "
                "persistent MCP session."
            )

        st.stop()


result = st.session_state.extraction_result

if result is not None:
    st.success(
        f"Loaded {st.session_state.tool_count} Playwright MCP tools."
    )

    snapshot: CatalogSnapshot | None = result.get(
        "structured_response"
    )

    if snapshot is not None:
        st.subheader(
            f"📦 {snapshot.product_count} products "
            f"from {snapshot.source_url}"
        )

        product_rows = [
            product.model_dump()
            for product in snapshot.products
        ]

        df = pd.DataFrame(product_rows)

        st.dataframe(
            df,
            use_container_width=True,
            hide_index=True,
        )

        st.download_button(
            label="Download CSV",
            data=df.to_csv(index=False),
            file_name="catalog.csv",
            mime="text/csv",
        )

        if snapshot.notes:
            st.info(snapshot.notes)

        with st.expander("Raw JSON"):
            st.json(snapshot.model_dump())

    else:
        st.warning("No structured result was returned.")

        messages = result.get("messages", [])

        if messages:
            final_message = messages[-1]
            st.write(
                getattr(
                    final_message,
                    "content",
                    final_message,
                )
            )

    with st.expander("Agent tool calls"):
        tool_call_found = False

        for message in result.get("messages", []):
            if (
                getattr(message, "type", "") == "ai"
                and getattr(message, "tool_calls", None)
            ):
                for tool_call in message.tool_calls:
                    tool_call_found = True

                    tool_name = tool_call.get(
                        "name",
                        "unknown_tool",
                    )

                    tool_args = tool_call.get(
                        "args",
                        {},
                    )

                    st.code(
                        f"{tool_name}({tool_args})",
                        language="python",
                    )

        if not tool_call_found:
            st.caption("No tool calls were recorded.")