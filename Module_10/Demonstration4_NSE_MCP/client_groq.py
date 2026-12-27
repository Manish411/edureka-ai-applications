"""Groq-powered MCP Client connecting to the local NSE India MCP server.

Usage:
    python client_groq.py "What is the live price of RELIANCE and is NSE open?"
    python client_groq.py   # starts interactive chat mode
"""

import asyncio
import json
import os
import sys
from pathlib import Path

from dotenv import load_dotenv
from groq import Groq
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

HERE = Path(__file__).resolve().parent
load_dotenv(HERE / ".env", override=True)

MODEL_NAME = os.getenv("MODEL_NAME", "openai/gpt-oss-120b").strip()
GROQ_API_KEY = os.getenv("GROQ_API_KEY", "").strip()

if not GROQ_API_KEY or "REPLACE_WITH" in GROQ_API_KEY:
    raise RuntimeError(
        "GROQ_API_KEY is missing in Demonstration4_NSE_MCP/.env. "
        "Copy it from Module_9 or add your Groq API key."
    )

SYSTEM_PROMPT = (
    "You are a concise, beginner-friendly Indian stock market assistant. "
    "Use the connected NSE MCP tools to fetch real live market data before answering. "
    "Present prices in INR (₹) clearly and never give personalized investment advice."
)


def mcp_tools_to_groq_tools(mcp_tools) -> list[dict]:
    """Convert MCP tool definitions into Groq's OpenAI-compatible tool schema."""
    return [
        {
            "type": "function",
            "function": {
                "name": tool.name,
                "description": tool.description or "",
                "parameters": tool.inputSchema or {"type": "object", "properties": {}},
            },
        }
        for tool in mcp_tools
    ]


async def ask_once(session: ClientSession, groq_client: Groq, groq_tools: list[dict], question: str) -> str:
    messages: list[dict] = [
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "user", "content": question},
    ]

    for _step in range(5):
        response = groq_client.chat.completions.create(
            model=MODEL_NAME,
            messages=messages,
            tools=groq_tools,
            tool_choice="auto",
            temperature=0.0,
            max_tokens=1024,
        )
        msg = response.choices[0].message

        if not msg.tool_calls:
            return msg.content or "(No response text returned.)"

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
            name = tc.function.name
            args = json.loads(tc.function.arguments or "{}")
            print(f"\n[Groq -> MCP Tool] {name}({args})")

            result = await session.call_tool(name, args)
            text_parts = [block.text for block in result.content if hasattr(block, "text")]
            payload = "\n".join(text_parts) if text_parts else "(empty)"

            preview = payload if len(payload) <= 280 else payload[:280] + "..."
            print(f"[MCP Server -> Groq] {preview}")

            messages.append(
                {
                    "role": "tool",
                    "tool_call_id": tc.id,
                    "content": payload,
                }
            )

    return "(Stopped after maximum tool-calling steps.)"


async def main() -> None:
    groq_client = Groq(api_key=GROQ_API_KEY)
    server_params = StdioServerParameters(
        command=sys.executable,
        args=[str(HERE / "server.py")],
    )

    print(f"Using Groq model: {MODEL_NAME}")
    print("Connecting to NSE India Live MCP Server over stdio...")

    async with stdio_client(server_params) as (read, write):
        async with ClientSession(read, write) as session:
            init = await session.initialize()
            tools_result = await session.list_tools()
            groq_tools = mcp_tools_to_groq_tools(tools_result.tools)

            print(f"Connected to: {init.serverInfo.name}")
            print("Discovered MCP tools:", ", ".join(t.name for t in tools_result.tools))

            if len(sys.argv) > 1:
                question = " ".join(sys.argv[1:])
                print(f"\nQuestion: {question}")
                answer = await ask_once(session, groq_client, groq_tools, question)
                print(f"\n=== Final Answer ===\n{answer}")
                return

            print("\nInteractive mode — type a question about NSE stocks (or 'exit' to quit).")
            while True:
                question = input("\nYou: ").strip()
                if not question or question.lower() in {"exit", "quit"}:
                    break
                answer = await ask_once(session, groq_client, groq_tools, question)
                print(f"\nAssistant:\n{answer}")


if __name__ == "__main__":
    asyncio.run(main())
