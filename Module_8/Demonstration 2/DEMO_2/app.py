import warnings
warnings.filterwarnings("ignore")

import streamlit as st
from dotenv import load_dotenv
load_dotenv()

import time
import uuid
import sqlite3
from typing_extensions import TypedDict
from langgraph.graph import StateGraph, START, END
from langgraph.checkpoint.sqlite import SqliteSaver

st.set_page_config(page_title="SQLite Checkpointing & Crash Recovery")
st.title("SQLite Checkpointing & Crash Recovery")
st.caption("Define any task and any steps — each one is checkpointed to a real SQLite file, live.")


class TaskState(TypedDict):
    task_name: str
    steps: list[str]
    current_step: int
    steps_completed: list[str]


def run_step(state: TaskState) -> dict:
    idx = state["current_step"]
    step_name = state["steps"][idx]
    time.sleep(1.2)   # simulated real work
    return {
        "steps_completed": state["steps_completed"] + [step_name],
        "current_step": idx + 1,
    }


def route_next(state: TaskState) -> str:
    return "continue" if state["current_step"] < len(state["steps"]) else "done"


@st.cache_resource
def build_graph():
    builder = StateGraph(TaskState)
    builder.add_node("run_step", run_step)
    builder.add_edge(START, "run_step")
    builder.add_conditional_edges("run_step", route_next, {"continue": "run_step", "done": END})

    conn = sqlite3.connect("checkpoints.sqlite", check_same_thread=False)
    return builder.compile(checkpointer=SqliteSaver(conn))


graph = build_graph()

if "thread_id" not in st.session_state:
    st.session_state.thread_id = None
if "crashed" not in st.session_state:
    st.session_state.crashed = False

task_name = st.text_input("Task name:", placeholder="e.g. rebuild search index")
raw_steps = st.text_input("Steps, comma-separated:", placeholder="e.g. fetch documents, tokenize, build embeddings, upload")
steps = [s.strip() for s in raw_steps.split(",") if s.strip()]
crash_after = st.selectbox("Simulate a crash after which step?", ["(no crash)"] + steps)


def run_with_live_progress(initial_state, config, total_steps, resume=False):
    """Streams the graph and shows a real-time status log + progress bar."""
    progress_bar = st.progress(0, text="Starting...")

    with st.status("Running task...", expanded=True) as status:
        input_arg = None if resume else initial_state
        done_count = len(initial_state.get("steps_completed", [])) if resume else 0

        for update in graph.stream(input_arg, config, stream_mode="updates"):
            completed = update["run_step"]["steps_completed"][-1]
            done_count = len(update["run_step"]["steps_completed"])

            st.write(f"✅ Checkpoint saved after: **{completed}**")
            progress_bar.progress(
                done_count / total_steps,
                text=f"{done_count}/{total_steps} steps complete ({int(100 * done_count / total_steps)}%)",
            )

            if crash_after != "(no crash)" and completed == crash_after and not resume:
                status.update(label=f"💥 Crashed after '{completed}'", state="error")
                st.session_state.crashed = True
                return False

        status.update(label="✅ Task complete", state="complete")
    return True


if st.button("▶️ Start Task", type="primary") and task_name and steps:
    thread_id = str(uuid.uuid4())
    st.session_state.thread_id = thread_id
    st.session_state.crashed = False
    config = {"configurable": {"thread_id": thread_id}}

    initial_state = {
        "task_name": task_name,
        "steps": steps,
        "current_step": 0,
        "steps_completed": [],
    }

    finished = run_with_live_progress(initial_state, config, len(steps))
    if finished:
        st.success("Task finished with no crash.")

if st.session_state.crashed and st.session_state.thread_id:
    st.markdown("---")
    st.warning("Task crashed mid-way. Click below to prove it recovers from SQLite, not memory.")

    if st.button("🔄 Resume From Last Checkpoint"):
        config = {"configurable": {"thread_id": st.session_state.thread_id}}
        state = graph.get_state(config)
        st.write(f"Recovered from SQLite: **{state.values['steps_completed']}**")

        total_steps = len(state.values["steps"])
        finished = run_with_live_progress(state.values, config, total_steps, resume=True)
        if finished:
            st.success("All remaining steps completed.")
            st.session_state.crashed = False