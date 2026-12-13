"""Streamlit UI for the Multi-LLM LCEL Chain demo (Module 6, Demo 6)."""

from __future__ import annotations

import streamlit as st

from src.chains import run_pipeline
from src.config import get_settings

st.set_page_config(page_title="LCEL Multi-LLM Chain Studio", layout="wide")
st.title("LCEL Multi-LLM Chain Studio")
st.caption(
    "Module 6 · Multiple LangChain Expression Language (`|`) chains using 3 Groq LLMs, "
    "`RunnableParallel`, `RunnablePassthrough.assign`, and `RunnableLambda`"
)

with st.sidebar:
    st.subheader("Configured Models")
    try:
        settings = get_settings()
        st.markdown(f"- **Chain 1 (Outline):** `{settings.fast_model}`")
        st.markdown(f"- **Chain 2A (Deep Dive):** `{settings.writer_model}`")
        st.markdown(f"- **Chain 2B & 4 (Analogy / Editor):** `{settings.reviewer_model}`")
    except Exception as exc:
        st.error(str(exc))

    st.subheader("Sample Topics")
    samples = [
        ("LangChain Expression Language (LCEL) and RunnableParallel", "Python backend engineers"),
        ("Tool Calling vs RAG in Agentic AI", "AI application developers"),
        ("Why Retry Middleware Matters for External APIs", "junior cloud engineers"),
    ]
    for i, (t, a) in enumerate(samples):
        if st.button(f"{t} ({a})", key=f"sample_{i}"):
            st.session_state["topic_input"] = t
            st.session_state["audience_input"] = a

col_a, col_b = st.columns([2, 1])
with col_a:
    topic = st.text_input(
        "Topic",
        key="topic_input",
        value=st.session_state.get("topic_input", "LangChain Expression Language (LCEL) and RunnableParallel"),
    )
with col_b:
    audience = st.text_input(
        "Target Audience",
        key="audience_input",
        value=st.session_state.get("audience_input", "Python backend engineers"),
    )

if st.button("Run Multi-LLM LCEL Pipeline", type="primary", disabled=not topic.strip()):
    with st.spinner("Running 4 LCEL stages across 3 Groq models..."):
        try:
            res = run_pipeline(topic, audience)
            models = res["models"]

            st.markdown("### Stage 4 · Final Synthesized Brief")
            st.caption(f"Synthesized by `{models['reviewer_llm']}` · {res['metrics']['summary']}")
            st.write(res["final_brief"])

            st.divider()
            st.markdown("### Intermediate LCEL Chain Outputs")

            with st.expander(f"Stage 1 · Outline (`{models['fast_llm']}`)", expanded=True):
                st.write(res["outline"])

            left, right = st.columns(2)
            with left:
                with st.expander(f"Stage 2A (Parallel) · Deep Dive (`{models['writer_llm']}`)", expanded=True):
                    st.write(res["branches"]["deep_dive"])
            with right:
                with st.expander(f"Stage 2B (Parallel) · Analogy & Pitfalls (`{models['reviewer_llm']}`)", expanded=True):
                    st.write(res["branches"]["analogy_and_pitfalls"])

            with st.expander("Stage 3 · Deterministic Metrics (`RunnableLambda`)", expanded=False):
                st.json(res["metrics"])
        except Exception as exc:
            st.error(f"Pipeline error: {exc}")
