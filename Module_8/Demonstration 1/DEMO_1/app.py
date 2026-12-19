import warnings
warnings.filterwarnings("ignore")

import streamlit as st
from dotenv import load_dotenv
load_dotenv()

import uuid
from typing_extensions import TypedDict
from langgraph.graph import StateGraph, START, END
from langgraph.checkpoint.memory import InMemorySaver
from langgraph.types import interrupt, Command

st.set_page_config(page_title="Human Approval Gate")
st.title("Human Approval Gate")
st.caption("Describe any action — the graph pauses with interrupt() and waits for your decision.")


class ActionState(TypedDict):
    action: str
    decision: str
    result: str


def propose_action(state: ActionState) -> dict:
    return {}


def human_approval(state: ActionState) -> dict:
    decision = interrupt({
        "question": "Approve this action?",
        "action": state["action"],
    })
    return {"decision": decision}


def execute_action(state: ActionState) -> dict:
    return {"result": f"Executed: {state['action']}"}


def cancel_action(state: ActionState) -> dict:
    return {"result": f"Cancelled: {state['action']}"}


def route_decision(state: ActionState) -> str:
    return "execute" if state["decision"] == "approve" else "cancel"


@st.cache_resource
def build_graph():
    builder = StateGraph(ActionState)
    builder.add_node("propose_action", propose_action)
    builder.add_node("human_approval", human_approval)
    builder.add_node("execute_action", execute_action)
    builder.add_node("cancel_action", cancel_action)

    builder.add_edge(START, "propose_action")
    builder.add_edge("propose_action", "human_approval")
    builder.add_conditional_edges(
        "human_approval",
        route_decision,
        {"execute": "execute_action", "cancel": "cancel_action"},
    )
    builder.add_edge("execute_action", END)
    builder.add_edge("cancel_action", END)

    return builder.compile(checkpointer=InMemorySaver())


graph = build_graph()

if "thread_id" not in st.session_state:
    st.session_state.thread_id = None
if "pending_interrupt" not in st.session_state:
    st.session_state.pending_interrupt = None
if "final_result" not in st.session_state:
    st.session_state.final_result = None

action = st.text_input(
    "Describe any action that needs approval:",
    placeholder="e.g. Send the refund email, Deploy to production, Delete old logs",
)

if st.button("Submit Request", type="primary") and action and not st.session_state.pending_interrupt:
    thread_id = str(uuid.uuid4())
    config = {"configurable": {"thread_id": thread_id}}
    st.session_state.thread_id = thread_id
    st.session_state.final_result = None

    result = graph.invoke(
        {"action": action, "decision": "", "result": ""},
        config,
    )

    if "__interrupt__" in result:
        st.session_state.pending_interrupt = result["__interrupt__"][0].value
    else:
        st.session_state.final_result = result["result"]

if st.session_state.pending_interrupt:
    payload = st.session_state.pending_interrupt
    st.warning(f"**Approval needed:** {payload['action']}")

    col1, col2 = st.columns(2)
    config = {"configurable": {"thread_id": st.session_state.thread_id}}

    if col1.button("✅ Approve"):
        result = graph.invoke(Command(resume="approve"), config)
        st.session_state.final_result = result["result"]
        st.session_state.pending_interrupt = None
        st.rerun()

    if col2.button("❌ Reject"):
        result = graph.invoke(Command(resume="reject"), config)
        st.session_state.final_result = result["result"]
        st.session_state.pending_interrupt = None
        st.rerun()

if st.session_state.final_result:
    st.markdown("### Final Result")
    st.success(st.session_state.final_result)