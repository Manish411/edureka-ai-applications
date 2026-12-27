from __future__ import annotations

import asyncio
import os

import streamlit as st
from dotenv import load_dotenv

from llm import active_provider, build_llm
from mcp_servers import DATA_DIR, DB_PATH, build_client
from run_pipeline import DEFAULT_TASK, SYSTEM_PROMPT

load_dotenv()

st.set_page_config(page_title="ShopEase MCP Report Pipeline", page_icon="📊", layout="wide")
st.title("📊 ShopEase Report Pipeline — SQLite MCP → Filesystem MCP")
st.caption("One agent, two chained MCP servers. It queries the database, then writes the report file.")

with st.sidebar:
    st.header("Environment")
    st.write(f"**LLM provider:** {active_provider()}")
    st.write(f"**Database:** `{os.path.basename(DB_PATH)}`")
    db_ready = os.path.exists(DB_PATH)
    st.write("**DB status:**", "✅ ready" if db_ready else "❌ run `python seed_data.py`")
    st.divider()
    st.markdown(
        "**Chain**\n\n"
        "1. `shopdb` — SQLite MCP\n"
        "2. `files` — Filesystem MCP (sandboxed to `data/`)\n\n"
        "The Filesystem server can only touch the `data/` folder — least privilege."
    )


async def run_pipeline(task: str):
    client = build_client()
    tools = await client.get_tools()
    from langchain.agents import create_agent

    agent = create_agent(build_llm(), tools, system_prompt=SYSTEM_PROMPT)
    result = await agent.ainvoke({"messages": [{"role": "user", "content": task}]})
    return tools, result


task = st.text_area("Task for the agent", value=DEFAULT_TASK, height=170)

if st.button("Run pipeline", type="primary", disabled=not os.path.exists(DB_PATH)):
    with st.spinner("Agent is querying the database and writing the report..."):
        try:
            tools, result = asyncio.run(run_pipeline(task))
        except Exception as exc:  # noqa: BLE001
            st.error(f"Pipeline error: {exc}")
            st.stop()

    st.success(f"Done. Loaded {len(tools)} MCP tools across 2 servers.")

    with st.expander("Tools available to the agent", expanded=False):
        st.write(", ".join(t.name for t in tools))

    st.subheader("Agent trace")
    for msg in result["messages"]:
        role = getattr(msg, "type", "?")
        content = getattr(msg, "content", "")
        tool_calls = getattr(msg, "tool_calls", None)
        if role == "human":
            st.chat_message("user").write(content)
        elif role == "ai":
            with st.chat_message("assistant"):
                if content:
                    st.write(content)
                if tool_calls:
                    for tc in tool_calls:
                        st.code(f"call {tc['name']}({tc['args']})", language="python")
        elif role == "tool":
            with st.chat_message("assistant"):
                st.caption(f"tool result — {getattr(msg, 'name', '')}")
                st.code(str(content)[:1500])

    report = os.path.join(DATA_DIR, "shopease_sales_report.md")
    if os.path.exists(report):
        st.subheader("📄 Generated report")
        with open(report, encoding="utf-8") as fh:
            report_text = fh.read()
        st.markdown(report_text)
        st.download_button("Download report", report_text, file_name="shopease_sales_report.md")
