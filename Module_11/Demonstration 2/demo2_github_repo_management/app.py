from __future__ import annotations

import asyncio
import os

import streamlit as st
from dotenv import load_dotenv

from github_mcp import build_client, describe_config
from llm import active_provider, build_llm
from run_github_agent import SYSTEM_PROMPT

load_dotenv()

st.set_page_config(page_title="ShopEase GitHub MCP", page_icon="🐙", layout="wide")
st.title("🐙 Repo Management — GitHub MCP Server")
st.caption("Browse, triage issues and summarise PRs on a real repository through Claude + MCP.")

repo_default = os.getenv("GITHUB_REPO", "octocat/Hello-World")

with st.sidebar:
    st.header("Environment")
    st.write(f"**LLM provider:** {active_provider()}")
    st.write(f"**GitHub MCP:** {describe_config()}")
    has_pat = bool(os.getenv("GITHUB_PERSONAL_ACCESS_TOKEN"))
    st.write("**PAT:**", "✅ set" if has_pat else "❌ missing (set GITHUB_PERSONAL_ACCESS_TOKEN)")
    st.divider()
    read_only = os.getenv("GITHUB_READ_ONLY", "1") in ("1", "true", "True")
    if read_only:
        st.success("Read-only mode ON — the agent cannot modify the repo.")
    else:
        st.warning("Read-only mode OFF — the agent CAN create/modify content.")

repo = st.text_input("Repository (owner/name)", value=repo_default)

presets = {
    "Triage open issues": (
        f"Look at '{repo}'. List the open issues and give a short triage summary: "
        "group by theme, flag bug vs feature, and suggest the top 3 to prioritise. Read only."
    ),
    "Summarise open PRs": (
        f"List the open pull requests in '{repo}' and summarise what each one changes "
        "in one line. Read only."
    ),
    "Explore the repo": (
        f"Describe the repository '{repo}': its purpose, main folders, and primary "
        "language, based on the README and file tree. Read only."
    ),
}

choice = st.radio("Task preset", list(presets.keys()), horizontal=True)
task = st.text_area("Task", value=presets[choice], height=130)


async def run_agent(task: str):
    client = build_client()
    tools = await client.get_tools()
    from langchain.agents import create_agent

    agent = create_agent(build_llm(), tools, system_prompt=SYSTEM_PROMPT)
    result = await agent.ainvoke({"messages": [{"role": "user", "content": task}]})
    return tools, result


if st.button("Run", type="primary", disabled=not os.getenv("GITHUB_PERSONAL_ACCESS_TOKEN")):
    with st.spinner("Talking to GitHub through the MCP server..."):
        try:
            tools, result = asyncio.run(run_agent(task))
        except Exception as exc:  # noqa: BLE001
            st.error(f"Error: {exc}")
            st.stop()

    st.success(f"Loaded {len(tools)} GitHub MCP tools.")
    with st.expander("Tool surface"):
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
                st.code(str(content)[:1200])
