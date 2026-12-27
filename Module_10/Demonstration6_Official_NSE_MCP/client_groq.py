"""No-code Official NSE India MCP Client powered by Groq.

Connects directly to NSE's two official remote MCP servers (Streamable HTTP,
zero auth, zero custom server.py):
  - nse-bhavcopy : https://mcp.nseindia.in/bhavcopy/cm/mcp  (5-yr EOD history)
  - cm-market    : https://mcp.nseindia.in/cmmkt/mcp        (live market snapshots)

Usage:
    python client_groq.py "Give me today's top gainers and compare RELIANCE vs TCS over 6 months."
    python client_groq.py   # interactive mode
"""

import asyncio
import json
import os
import sys
from contextlib import AsyncExitStack
from pathlib import Path
from typing import Any

from dotenv import load_dotenv
from groq import Groq
from mcp import ClientSession
from mcp.client.streamable_http import streamablehttp_client

HERE = Path(__file__).resolve().parent
load_dotenv(HERE / ".env", override=True)

MODEL_NAME = os.getenv("MODEL_NAME", "openai/gpt-oss-120b").strip()
GROQ_API_KEY = os.getenv("GROQ_API_KEY", "").strip()

OFFICIAL_NSE_SERVERS = {
    "nse-bhavcopy": "https://mcp.nseindia.in/bhavcopy/cm/mcp",
    "cm-market": "https://mcp.nseindia.in/cmmkt/mcp",
}

# Curated official tools sent to Groq so we stay well within Groq's 8,000 TPM limit.
# (Both official servers expose 42+ tools total; sending all raw schemas exceeds 10k tokens.)
CURATED_TOOLS = {
    "nse-bhavcopy": {
        "search_symbols",
        "get_bulk_quote",
        "compare_stocks",
        "get_52_week_high_low",
        "moving_average",
        "get_index_valuation",
        "get_market_mood",
        "get_market_breadth",
        "get_price_performance",
    },
    "cm-market": {
        "cm_get_stock_quote",
        "cm_get_index_quote",
        "nse_get_gainers",
        "nse_get_losers",
        "cm_get_market_wrap",
        "cm_get_live_indices",
    },
}

SYSTEM_PROMPT = (
    "You are a concise, beginner-friendly Indian stock market assistant connected directly "
    "to NSE India's two official MCP servers:\n"
    "- `cm-market`: live intraday snapshots (1-3 min delay), quotes, top gainers/losers, market wrap.\n"
    "- `nse-bhavcopy`: ~5 years of End-of-Day historical data, moving averages, 52W range, valuation.\n"
    "Always call the appropriate official NSE tool(s) before answering. "
    "Format prices in INR (₹) cleanly and never give personalized investment advice."
)


def _alias(server_name: str, tool_name: str) -> str:
    prefix = server_name.replace("-", "_")
    return f"{prefix}__{tool_name}"


async def connect_and_discover(
    stack: AsyncExitStack,
    selected_servers: dict[str, str],
) -> tuple[dict[str, ClientSession], list[dict[str, Any]], dict[str, tuple[str, str]]]:
    sessions: dict[str, ClientSession] = {}
    groq_tools: list[dict[str, Any]] = []
    tool_router: dict[str, tuple[str, str]] = {}

    for server_name, url in selected_servers.items():
        read, write, _ = await stack.enter_async_context(
            streamablehttp_client(url, timeout=30)
        )
        session = await stack.enter_async_context(ClientSession(read, write))
        await session.initialize()
        sessions[server_name] = session

        allowed = CURATED_TOOLS.get(server_name)
        tools_resp = await session.list_tools()
        for tool in tools_resp.tools:
            if allowed is not None and tool.name not in allowed:
                continue
            aliased = _alias(server_name, tool.name)
            tool_router[aliased] = (server_name, tool.name)
            short_desc = (tool.description or "").replace("\n", " ").strip()[:180]
            groq_tools.append(
                {
                    "type": "function",
                    "function": {
                        "name": aliased,
                        "description": f"[{server_name}] {short_desc}",
                        "parameters": tool.inputSchema or {"type": "object", "properties": {}},
                    },
                }
            )

    return sessions, groq_tools, tool_router


async def ask_once(
    sessions: dict[str, ClientSession],
    groq_client: Groq,
    groq_tools: list[dict[str, Any]],
    tool_router: dict[str, tuple[str, str]],
    question: str,
) -> tuple[str, list[dict[str, Any]]]:
    messages: list[dict[str, Any]] = [
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "user", "content": question},
    ]
    trace: list[dict[str, Any]] = []

    for _step in range(6):
        response = groq_client.chat.completions.create(
            model=MODEL_NAME,
            messages=messages,
            tools=groq_tools,
            tool_choice="auto",
            temperature=0.0,
            max_tokens=1500,
        )
        msg = response.choices[0].message

        if not msg.tool_calls:
            return msg.content or "(No response text returned.)", trace

        messages.append(
            {
                "role": "assistant",
                "content": msg.content or "",
                "tool_calls": [
                    {
                        "id": tc.id,
                        "type": "function",
                        "function": {
                            "name": tc.function.name,
                            "arguments": tc.function.arguments,
                        },
                    }
                    for tc in msg.tool_calls
                ],
            }
        )

        for tc in msg.tool_calls:
            aliased = tc.function.name
            args = json.loads(tc.function.arguments or "{}")
            server_name, real_tool = tool_router[aliased]
            session = sessions[server_name]

            print(f"\n[Groq -> {server_name}] {real_tool}({args})")
            result = await session.call_tool(real_tool, args)
            text_parts = [b.text for b in result.content if hasattr(b, "text")]
            payload = "\n".join(text_parts) if text_parts else "(empty)"

            # Keep oversized historical payloads bounded for LLM context
            llm_payload = payload if len(payload) <= 12000 else payload[:12000] + "\n...(truncated)"
            preview = payload if len(payload) <= 260 else payload[:260] + "..."
            print(f"[{server_name} -> Groq] {preview}")

            trace.append(
                {
                    "server": server_name,
                    "url": OFFICIAL_NSE_SERVERS[server_name],
                    "tool": real_tool,
                    "args": args,
                    "is_error": bool(getattr(result, "isError", False)),
                    "result": llm_payload,
                }
            )

            messages.append(
                {
                    "role": "tool",
                    "tool_call_id": tc.id,
                    "content": llm_payload,
                }
            )

    return "(Stopped after maximum tool-calling steps.)", trace


async def main() -> None:
    if not GROQ_API_KEY or "REPLACE_WITH" in GROQ_API_KEY:
        raise RuntimeError(
            "GROQ_API_KEY is missing in Demonstration6_Official_NSE_MCP/.env. "
            "Copy it from Module_9 or add your Groq API key."
        )

    groq_client = Groq(api_key=GROQ_API_KEY)
    print(f"Using Groq model: {MODEL_NAME}")
    print("Connecting directly to official NSE India MCP servers (Streamable HTTP)...")

    async with AsyncExitStack() as stack:
        sessions, groq_tools, tool_router = await connect_and_discover(
            stack, OFFICIAL_NSE_SERVERS
        )
        print(f"Connected to {len(sessions)} official NSE servers!")
        print(f"Total tools discovered from NSE: {len(groq_tools)}")

        if len(sys.argv) > 1:
            question = " ".join(sys.argv[1:])
            print(f"\nQuestion: {question}")
            answer, _ = await ask_once(sessions, groq_client, groq_tools, tool_router, question)
            print(f"\n=== Final Answer ===\n{answer}")
            return

        print("\nInteractive mode — ask any live or historical NSE question ('exit' to quit).")
        while True:
            question = input("\nYou: ").strip()
            if not question or question.lower() in {"exit", "quit"}:
                break
            answer, _ = await ask_once(sessions, groq_client, groq_tools, tool_router, question)
            print(f"\nAssistant:\n{answer}")


if __name__ == "__main__":
    asyncio.run(main())
