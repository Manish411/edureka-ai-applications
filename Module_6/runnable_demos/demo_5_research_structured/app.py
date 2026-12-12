"""Streamlit UI entrypoint for the structured Research Assistant (Module 6, Demo 5)."""

from __future__ import annotations

import streamlit as st

from src.agent import run_research_query
from src.config import get_settings

st.set_page_config(page_title="Structured Research Assistant", layout="wide")
st.title("Structured Research Assistant")
st.caption("Module 6 · Tool-using ReAct agent with modular folders (config, prompts, tools, agent)")

example_questions = [
    "Find a recent estimate for the population of Japan and calculate 2% of it.",
    "What is the current population of India and what is 1.5% of it?",
    "Find the height of Mount Everest in meters and convert it to feet (multiply by 3.28084).",
]

with st.sidebar:
    st.subheader("Configuration")
    try:
        settings = get_settings()
        st.success(f"Model: `{settings.model_name}`")
        st.caption(f"Timeout: {settings.request_timeout_seconds}s · Max search results: {settings.max_search_results}")
    except Exception as exc:
        st.error(str(exc))

    st.subheader("Sample Prompts")
    for idx, sample in enumerate(example_questions):
        if st.button(sample, key=f"sample_{idx}"):
            st.session_state["question_input"] = sample

question = st.text_input(
    "Your research question:",
    key="question_input",
    placeholder="Find a recent estimate for the population of Japan and calculate 2% of it.",
)

if st.button("Ask", type="primary", disabled=not question.strip()):
    with st.spinner("Reasoning, searching the web, and running tools..."):
        try:
            result = run_research_query(question)
            st.markdown("### Final Answer")
            st.write(result["answer"])

            with st.expander(f"Agent Tool Trace ({len(result['steps'])} calls)", expanded=True):
                if not result["steps"]:
                    st.info("The model answered directly without calling tools.")
                for i, step in enumerate(result["steps"], start=1):
                    st.markdown(f"**Step {i}: `{step['tool']}`**")
                    st.json(step["args"])
                    if step["output_preview"]:
                        st.text(step["output_preview"])
        except Exception as exc:
            st.error(f"Agent error: {exc}")
