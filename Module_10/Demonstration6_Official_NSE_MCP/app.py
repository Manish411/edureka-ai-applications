"""Streamlit UI for Demo 6: Official No-Code NSE India MCP Servers + Groq.

Connects directly to:
  - nse-bhavcopy : https://mcp.nseindia.in/bhavcopy/cm/mcp
  - cm-market    : https://mcp.nseindia.in/cmmkt/mcp

Run:
    streamlit run app.py --server.port 8541
"""

import asyncio
import json
import os
from contextlib import AsyncExitStack
from typing import Any

import streamlit as st
from groq import Groq

from client_groq import (
    CURATED_TOOLS,
    GROQ_API_KEY,
    MODEL_NAME,
    OFFICIAL_NSE_SERVERS,
    ask_once,
    connect_and_discover,
)

SAMPLE_QUESTIONS = [
    "Give me a quick NSE market wrap for the latest session.",
    "Who are the top 5 gainers today on NSE?",
    "Compare RELIANCE and TCS performance over the last 6 months.",
    "What is the 52-week high/low and 50-day moving average for INFY?",
    "What is the current NIFTY 50 valuation (P/E, P/B, dividend yield)?",
]


async def _discover_by_server(selected: dict[str, str]) -> dict[str, list[dict[str, Any]]]:
    grouped: dict[str, list[dict[str, Any]]] = {}
    async with AsyncExitStack() as stack:
        sessions, _groq_tools, _router = await connect_and_discover(stack, selected)
        for name, session in sessions.items():
            tools_resp = await session.list_tools()
            grouped[name] = [
                {
                    "name": t.name,
                    "description": t.description or "",
                    "schema": t.inputSchema or {},
                    "active": t.name in CURATED_TOOLS.get(name, set()),
                }
                for t in tools_resp.tools
            ]
    return grouped


async def _run_turn(selected: dict[str, str], question: str) -> tuple[str, list[dict[str, Any]]]:
    groq_client = Groq(api_key=GROQ_API_KEY)
    async with AsyncExitStack() as stack:
        sessions, groq_tools, tool_router = await connect_and_discover(stack, selected)
        return await ask_once(sessions, groq_client, groq_tools, tool_router, question)


@st.cache_data(ttl=300, show_spinner=False)
def _cached_discovery(server_names: tuple[str, ...]) -> dict[str, list[dict[str, Any]]]:
    selected = {k: OFFICIAL_NSE_SERVERS[k] for k in server_names}
    return asyncio.run(_discover_by_server(selected))


st.set_page_config(
    page_title="Module 10 Demo 6 — Official NSE MCP + Groq",
    page_icon="🏛️",
    layout="wide",
)

st.title("🏛️ Official NSE India MCP Servers + Groq (No-Code Server Demo)")
st.caption(
    "Zero custom `server.py`! Connects straight to NSE's official remote **Streamable HTTP** MCP servers "
    "at `nseindia.in/nse-mcp` using **Groq** (`" + MODEL_NAME + "`)."
)

if not GROQ_API_KEY or "REPLACE_WITH" in GROQ_API_KEY:
    st.error(
        "Missing `GROQ_API_KEY` in `Module_10/Demonstration6_Official_NSE_MCP/.env`. "
        "Copy it from `Module_9` or add your Groq API key."
    )
    st.stop()

with st.sidebar:
    st.header("🌐 Official NSE MCP Servers")
    use_cmmkt = st.checkbox("`cm-market` (Live Intraday)", value=True)
    use_bhavcopy = st.checkbox("`nse-bhavcopy` (5-Yr Historical EOD)", value=True)

    enabled_names = tuple(
        k for k, on in [("cm-market", use_cmmkt), ("nse-bhavcopy", use_bhavcopy)] if on
    )
    if not enabled_names:
        st.warning("Enable at least one NSE MCP server.")
        st.stop()

    selected_servers = {k: OFFICIAL_NSE_SERVERS[k] for k in enabled_names}

    try:
        grouped = _cached_discovery(enabled_names)
        total = sum(len(v) for v in grouped.values())
        active_total = sum(1 for v in grouped.values() for t in v if t["active"])
        st.success(f"Connected · {total} official tools ({active_total} active for Groq)")
        for srv_name, tools in grouped.items():
            active_count = sum(1 for t in tools if t["active"])
            st.subheader(f"{srv_name} ({active_count}/{len(tools)} active)")
            st.caption(f"`{OFFICIAL_NSE_SERVERS[srv_name]}`")
            with st.expander(f"View all {len(tools)} tools from {srv_name}"):
                for t in tools:
                    badge = "✅" if t["active"] else "⚪"
                    st.markdown(f"{badge} **`{t['name']}`** — {(t['description'] or '').splitlines()[0][:120]}")
    except Exception as exc:
        st.error(f"Connection error: {exc}")

    if st.button("🔄 Refresh Tool List"):
        _cached_discovery.clear()
        st.rerun()

    st.divider()
    st.caption("Source: Official NSE India MCP servers (no API key / auth required). Educational demo only.")

if "messages" not in st.session_state:
    st.session_state.messages = []

st.markdown("**Try a question (live + historical):**")
cols = st.columns(len(SAMPLE_QUESTIONS))
queued_prompt = None
for idx, q in enumerate(SAMPLE_QUESTIONS):
    if cols[idx].button(q, use_container_width=True, key=f"q_{idx}"):
        queued_prompt = q

for entry in st.session_state.messages:
    with st.chat_message(entry["role"]):
        st.markdown(entry["content"])
        if entry.get("trace"):
            with st.expander(f"🔍 Official MCP Trace ({len(entry['trace'])} call(s))"):
                for step in entry["trace"]:
                    st.markdown(
                        f"**Groq → `{step['server']}`** · `{step['tool']}({step['args']})`  \n"
                        f"Endpoint: `{step['url']}`"
                    )
                    try:
                        st.json(json.loads(step["result"]))
                    except Exception:
                        st.code(step["result"])

user_prompt = st.chat_input("Ask about live quotes, gainers/losers, 52W high/low, moving averages, or P/E valuation...")
prompt = queued_prompt or user_prompt

if prompt:
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    with st.chat_message("assistant"):
        with st.spinner("Groq is routing your question to NSE's official MCP servers..."):
            try:
                answer, trace = asyncio.run(_run_turn(selected_servers, prompt))
                st.markdown(answer)
                if trace:
                    with st.expander(f"🔍 Official MCP Trace ({len(trace)} call(s))"):
                        for step in trace:
                            st.markdown(
                                f"**Groq → `{step['server']}`** · `{step['tool']}({step['args']})`  \n"
                                f"Endpoint: `{step['url']}`"
                            )
                            try:
                                st.json(json.loads(step["result"]))
                            except Exception:
                                st.code(step["result"])
                st.session_state.messages.append(
                    {"role": "assistant", "content": answer, "trace": trace}
                )
            except Exception as exc:
                err_msg = f"Error calling official NSE MCP servers: {exc}"
                st.error(err_msg)
                st.session_state.messages.append(
                    {"role": "assistant", "content": err_msg, "trace": []}
                )
