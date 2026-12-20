import uuid

import streamlit as st
from dotenv import load_dotenv
from langsmith import Client

from demo1_tracing import SAMPLE_MESSAGES, answer_customer, inspect_run
from shopease_llm import trace_destination, tracing_enabled
from support_agent import build_agent

load_dotenv()

st.set_page_config(page_title="ShopEase — Traced Support Agent", page_icon="🔎")
st.title("🔎 ShopEase Support Agent — traced in LangSmith")


@st.cache_resource(show_spinner=False)
def _agent():
    return build_agent()


with st.sidebar:
    st.header("Session")
    st.write(f"**Agent:** `{trace_destination()}`")
    st.write(f"**Tracing:** {'✅ on' if tracing_enabled() else '⚠️ off'}")
    if not tracing_enabled():
        st.warning("Set LANGSMITH_TRACING=true and LANGSMITH_API_KEY in .env.")
    st.divider()
    st.header("Sample messages")
    picked = st.radio("Pick one, or type your own below:",
                      ["(type my own)"] + SAMPLE_MESSAGES, index=0)

if "session_id" not in st.session_state:
    st.session_state.session_id = f"ui-{uuid.uuid4().hex[:8]}"

default = "" if picked == "(type my own)" else picked
message = st.text_area("Customer message", value=default, height=110)

if st.button("Send to agent", type="primary", disabled=not message.strip()):
    try:
        with st.spinner("Agent working…"):
            out = answer_customer(_agent(), message.strip(), st.session_state.session_id)
    except Exception as exc:                      # auth / network / model errors
        st.error(f"Agent call failed: {exc}")
    else:
        st.subheader("Reply")
        st.write(out["reply"])

        st.caption("Tools called: " + (", ".join(out["tool_calls"]) or "none"))

        if out["trace_url"]:
            st.link_button("Open this trace in LangSmith ↗", out["trace_url"])
            st.session_state.last_run_id = out["run_id"]

        with st.expander("Span metrics (latency, tokens, cost)"):
            if tracing_enabled() and out["run_id"]:
                st.json(inspect_run(Client(), out["run_id"]))
            else:
                st.info("Enable tracing to read span metrics back from LangSmith.")

# ---- Topic 11: human annotation straight from the UI ----------------------
if st.session_state.get("last_run_id") and tracing_enabled():
    st.divider()
    st.subheader("Annotate this run")
    col_a, col_b = st.columns([1, 3])
    with col_a:
        score = st.selectbox("Score", [1.0, 0.5, 0.0],
                             format_func=lambda v: {1.0: "👍 good", 0.5: "😐 partial",
                                                    0.0: "👎 bad"}[v])
    with col_b:
        comment = st.text_input("Comment (optional)")
    if st.button("Submit feedback"):
        try:
            Client().create_feedback(
                run_id=st.session_state.last_run_id,
                key="helpfulness",
                score=score,
                comment=comment or None,
            )
            st.success("Feedback recorded on the run.")
        except Exception as exc:
            st.error(f"Could not submit feedback: {exc}")
