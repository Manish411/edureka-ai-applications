"""Streamlit UI for the 4-Agent Consulting Workflow (Module 8, Demo 4)."""

from __future__ import annotations

import streamlit as st

from consulting_graph import DEFAULT_QUESTION, build_graph, initial_state

st.set_page_config(page_title="4-Agent Consulting Workflow", layout="wide")
st.title("4-Agent Consulting Workflow with Critic Feedback Loop")
st.caption("Module 8 · Demo 4 — Researcher -> Analyst <-> Critic -> Report (LangGraph + Groq)")

with st.sidebar:
    st.subheader("Workflow Architecture")
    st.markdown(
        "1. **Researcher Agent**: Collects market intelligence & risk evidence.\n"
        "2. **Analyst Agent**: Develops risk matrix & sourcing recommendations.\n"
        "3. **Critic Agent**: Scores draft against 5 consulting standards and sends work "
        "back to the Analyst if gaps remain.\n"
        "4. **Report Agent**: Produces the final client-ready brief."
    )
    max_revisions = st.slider("Max Critic -> Analyst revisions", 0, 3, 2)

question = st.text_area("Client Question:", value=DEFAULT_QUESTION, height=95)

if st.button("Run Consulting Workflow", type="primary", disabled=not question.strip()):
    graph = build_graph()
    state = initial_state(question=question, max_revisions=max_revisions)

    trace_items = []
    final_report = ""

    with st.status("Running 4-agent consulting workflow...", expanded=True) as status_box:
        for update in graph.stream(state, stream_mode="updates"):
            for node_name, delta in update.items():
                if node_name == "researcher":
                    st.write("🔎 **Researcher Agent** collected market intelligence.")
                    trace_items.append(("Researcher Agent", "Initial Evidence", delta["research_notes"]))
                elif node_name == "analyst":
                    rnd = delta["revision_count"]
                    tag = "Initial Draft" if rnd == 1 else f"Revision #{rnd - 1}"
                    st.write(f"📊 **Analyst Agent** completed **{tag}**.")
                    trace_items.append((f"Analyst Agent ({tag})", "Draft Analysis", delta["analysis_draft"]))
                elif node_name == "critic":
                    verdict = delta["critique_status"].upper()
                    score = delta["critique_score"]
                    if delta["critique_status"] == "revise":
                        st.warning(f"🧐 **Critic Agent** verdict: **{verdict}** ({score}/10) -> Sending back to Analyst!")
                    else:
                        st.success(f"✅ **Critic Agent** verdict: **{verdict}** ({score}/10) -> Proceeding to Report Agent.")
                    trace_items.append((f"Critic Agent ({verdict} · {score}/10)", "Review Notes", delta["critique_feedback"]))
                elif node_name == "report":
                    st.write("📄 **Report Agent** generated the final client-ready report.")
                    final_report = delta["final_report"]

        status_box.update(label="✅ Consulting workflow complete", state="complete")

    st.markdown("### Final Client-Ready Report")
    st.markdown(final_report)

    st.divider()
    st.markdown("### Agent Execution & Feedback Loop Trace")
    for idx, (title, subtitle, body) in enumerate(trace_items, start=1):
        with st.expander(f"Step {idx}: {title} — {subtitle}", expanded=(idx > 1 and "Critic" in title)):
            st.markdown(body)
