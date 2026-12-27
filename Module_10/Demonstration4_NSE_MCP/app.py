"""Streamlit UI for the NSE India Live MCP Server + Groq AI Client.

Run:
    streamlit run app.py --server.port 8540
"""

import asyncio
import json
import os
import sys
from pathlib import Path
from typing import Any

import streamlit as st
from dotenv import load_dotenv
from groq import Groq
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

HERE = Path(__file__).resolve().parent
load_dotenv(HERE / ".env", override=True)

MODEL_NAME = os.getenv("MODEL_NAME", "openai/gpt-oss-120b").strip()
GROQ_API_KEY = os.getenv("GROQ_API_KEY", "").strip()

SYSTEM_PROMPT = (
    "You are a concise, beginner-friendly Indian stock market assistant. "
    "Use the connected NSE MCP tools to fetch real live market data before answering. "
    "Present prices in INR (₹) clearly and never give personalized investment advice."
)

SAMPLE_QUESTIONS = [
    "Is the NSE market open right now?",
    "Compare RELIANCE and TCS side by side.",
    "What is the current live quote for INFY?",
    "How is NIFTY 50 performing today?",
    "Show the latest FII and DII activity on NSE.",
]


def _server_params() -> StdioServerParameters:
    return StdioServerParameters(
        command=sys.executable,
        args=[str(HERE / "server.py")],
    )


def _mcp_tools_to_groq_tools(mcp_tools: list[Any]) -> list[dict[str, Any]]:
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


async def _fetch_discovered_capabilities() -> dict[str, Any]:
    async with stdio_client(_server_params()) as (read, write):
        async with ClientSession(read, write) as session:
            init = await session.initialize()
            tools = (await session.list_tools()).tools
            resources = (await session.list_resource_templates()).resourceTemplates
            return {
                "server_name": init.serverInfo.name,
                "tools": [
                    {
                        "name": t.name,
                        "description": t.description or "",
                        "schema": t.inputSchema or {},
                    }
                    for t in tools
                ],
                "resource_templates": [
                    {
                        "uri": r.uriTemplate,
                        "description": r.description or "",
                    }
                    for r in resources
                ],
            }


async def _run_mcp_groq_turn(question: str) -> tuple[str, list[dict[str, Any]]]:
    groq_client = Groq(api_key=GROQ_API_KEY)
    trace: list[dict[str, Any]] = []

    async with stdio_client(_server_params()) as (read, write):
        async with ClientSession(read, write) as session:
            await session.initialize()
            tools_result = await session.list_tools()
            groq_tools = _mcp_tools_to_groq_tools(tools_result.tools)

            messages: list[dict[str, Any]] = [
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
                    name = tc.function.name
                    args = json.loads(tc.function.arguments or "{}")
                    result = await session.call_tool(name, args)
                    text_parts = [b.text for b in result.content if hasattr(b, "text")]
                    payload = "\n".join(text_parts) if text_parts else "(empty)"

                    trace.append(
                        {
                            "tool": name,
                            "args": args,
                            "is_error": bool(getattr(result, "isError", False)),
                            "result": payload,
                        }
                    )

                    messages.append(
                        {
                            "role": "tool",
                            "tool_call_id": tc.id,
                            "content": payload,
                        }
                    )

    return "(Stopped after maximum tool-calling steps.)", trace


def _run_async(coro):
    return asyncio.run(coro)


@st.cache_data(ttl=300, show_spinner=False)
def _cached_capabilities() -> dict[str, Any]:
    return _run_async(_fetch_discovered_capabilities())


st.set_page_config(
    page_title="Module 10 — NSE MCP + Groq Demo",
    page_icon="📈",
    layout="wide",
)

st.title("📈 NSE India Live MCP + Groq Assistant")
st.caption(
    "Live demo: **Streamlit UI (Host)** ↔ **Groq LLM** + **Local NSE MCP Server (`server.py`)** → **NSE India Data**"
)

if not GROQ_API_KEY or "REPLACE_WITH" in GROQ_API_KEY:
    st.error(
        "Missing `GROQ_API_KEY` in `Module_10/Demonstration4_NSE_MCP/.env`. "
        "Please add your Groq API key and refresh."
    )
    st.stop()

with st.sidebar:
    st.header("🔌 MCP Connection")
    st.markdown(f"**LLM Model:** `{MODEL_NAME}`")
    try:
        caps = _cached_capabilities()
        st.success(f"Server ready: {caps['server_name']}")

        st.subheader(f"Discovered Tools ({len(caps['tools'])})")
        for t in caps["tools"]:
            with st.expander(f"🛠️ `{t['name']}`"):
                st.write(t["description"])
                props = t["schema"].get("properties", {})
                if props:
                    st.caption("Inputs:")
                    st.json(props)
                else:
                    st.caption("Inputs: none")

        if caps["resource_templates"]:
            st.subheader("Resource Templates")
            for r in caps["resource_templates"]:
                st.markdown(f"- `{r['uri']}` — {r['description']}")
    except Exception as exc:
        st.error(f"Could not inspect MCP server: {exc}")

    if st.button("🔄 Refresh Tool List"):
        _cached_capabilities.clear()
        st.rerun()

    st.divider()
    st.caption("Demo data via `NseKit` (community library, not official NSE). Educational only — not financial advice.")

if "messages" not in st.session_state:
    st.session_state.messages = []

st.markdown("**Try a quick question:**")
cols = st.columns(len(SAMPLE_QUESTIONS))
queued_prompt = None
for idx, q in enumerate(SAMPLE_QUESTIONS):
    if cols[idx].button(q, use_container_width=True, key=f"sample_{idx}"):
        queued_prompt = q

for entry in st.session_state.messages:
    with st.chat_message(entry["role"]):
        st.markdown(entry["content"])
        if entry.get("trace"):
            with st.expander(f"🔍 MCP Trace ({len(entry['trace'])} tool call(s))"):
                for step in entry["trace"]:
                    st.markdown(f"**Groq → MCP Tool:** `{step['tool']}({step['args']})`")
                    try:
                        st.json(json.loads(step["result"]))
                    except Exception:
                        st.code(step["result"])

user_prompt = st.chat_input("Ask about NSE market status, stocks (RELIANCE, TCS, INFY), NIFTY 50, or FII/DII...")
prompt = queued_prompt or user_prompt

if prompt:
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    with st.chat_message("assistant"):
        with st.spinner("Groq is discovering and calling NSE MCP tools..."):
            try:
                answer, trace = _run_async(_run_mcp_groq_turn(prompt))
                st.markdown(answer)
                if trace:
                    with st.expander(f"🔍 MCP Trace ({len(trace)} tool call(s))"):
                        for step in trace:
                            st.markdown(f"**Groq → MCP Tool:** `{step['tool']}({step['args']})`")
                            try:
                                st.json(json.loads(step["result"]))
                            except Exception:
                                st.code(step["result"])
                st.session_state.messages.append(
                    {"role": "assistant", "content": answer, "trace": trace}
                )
            except Exception as exc:
                err_msg = f"Error running NSE MCP query: {exc}"
                st.error(err_msg)
                st.session_state.messages.append(
                    {"role": "assistant", "content": err_msg, "trace": []}
                )
