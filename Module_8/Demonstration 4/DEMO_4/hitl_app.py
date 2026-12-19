"""Streamlit UI for the Human-in-the-Loop Consulting Workflow (Module 8, Demo 4B)."""

from __future__ import annotations

import uuid

import streamlit as st
from langgraph.types import Command

from consulting_graph import DEFAULT_QUESTION
from consulting_hitl_graph import build_hitl_graph, initial_hitl_state

st.set_page_config(page_title="Consulting Workflow — Human Approval Gate", layout="wide")
st.title("4-Agent Consulting Workflow with Human-in-the-Loop Gate")
st.caption(
    "Module 8 · Demo 4B — Researcher -> Analyst -> Critic (Advisory) -> "
    "Human Approval (interrupt) <-> Analyst / Report"
)


@st.cache_resource
def get_hitl_graph():
    return build_hitl_graph()


graph = get_hitl_graph()

if "hitl_thread_id" not in st.session_state:
    st.session_state.hitl_thread_id = None
if "hitl_interrupt" not in st.session_state:
    st.session_state.hitl_interrupt = None
if "hitl_final" not in st.session_state:
    st.session_state.hitl_final = None

with st.sidebar:
    st.subheader("How Demo 4B Differs from Demo 4A")
    st.markdown(
        "1. **Researcher Agent** gathers market intelligence.\n"
        "2. **Analyst Agent** drafts recommendations.\n"
        "3. **Critic Agent** scores and writes advisory feedback.\n"
        "4. **Human Gate (`interrupt`)**: The graph pauses and lets **you** decide "
        "whether to send work back to the Analyst (with optional notes) or approve for the **Report Agent**."
    )
    if st.button("Reset Session"):
        st.session_state.hitl_thread_id = None
        st.session_state.hitl_interrupt = None
        st.session_state.hitl_final = None
        st.rerun()

question = st.text_area("Client Question:", value=DEFAULT_QUESTION, height=90)

if st.button("Start Consulting Workflow", type="primary", disabled=not question.strip() or bool(st.session_state.hitl_interrupt)):
    thread_id = str(uuid.uuid4())
    st.session_state.hitl_thread_id = thread_id
    st.session_state.hitl_final = None
    config = {"configurable": {"thread_id": thread_id}}

    with st.spinner("Running Researcher -> Analyst -> Critic, then pausing for human approval..."):
        res = graph.invoke(initial_hitl_state(question), config)

    if "__interrupt__" in res:
        st.session_state.hitl_interrupt = res["__interrupt__"][0].value
    else:
        st.session_state.hitl_final = res

if st.session_state.hitl_interrupt:
    payload = st.session_state.hitl_interrupt
    config = {"configurable": {"thread_id": st.session_state.hitl_thread_id}}

    st.warning(
        f"⏸️ **Human Approval Needed (Draft Round {payload['revision_count']})** — "
        f"Critic advisory score: **{payload['critic_score']}/10** "
        f"(suggested: **{payload['critic_suggestion'].upper()}**)"
    )

    col_left, col_right = st.columns(2)
    with col_left:
        st.markdown("#### Analyst Draft")
        st.markdown(payload["analysis_draft"])
    with col_right:
        st.markdown("#### Critic Advisory Review")
        st.info(payload["critic_feedback"])

    human_notes = st.text_input(
        "Optional instructions for Analyst (used if sending back for revision):",
        placeholder="e.g. Add quantified 90-day KPIs and a China+1 OSAT fallback table.",
    )

    btn_approve, btn_revise = st.columns(2)
    if btn_approve.button("✅ Approve & Generate Report", type="primary"):
        with st.spinner("Approved — Report Agent generating final brief..."):
            res = graph.invoke(Command(resume={"decision": "approve", "notes": human_notes}), config)
        st.session_state.hitl_interrupt = None
        st.session_state.hitl_final = res
        st.rerun()

    if btn_revise.button("🔁 Send Back to Analyst for Revision"):
        with st.spinner("Revising with Analyst -> Critic -> pausing for next review..."):
            res = graph.invoke(Command(resume={"decision": "revise", "notes": human_notes}), config)
        if "__interrupt__" in res:
            st.session_state.hitl_interrupt = res["__interrupt__"][0].value
        else:
            st.session_state.hitl_interrupt = None
            st.session_state.hitl_final = res
        st.rerun()

if st.session_state.hitl_final:
    final = st.session_state.hitl_final
    st.markdown("### Final Client-Ready Report (Human Approved)")
    st.markdown(final["final_report"])

    with st.expander(f"Full Agent & Human Decision Trace ({len(final['history'])} steps)"):
        for i, item in enumerate(final["history"], start=1):
            st.markdown(f"**Step {i}: {item['agent']} (Round {item['round']})**")
            st.write(item["summary"])
            if i < len(final["history"]):
                st.divider()
