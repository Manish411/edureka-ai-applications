import warnings
warnings.filterwarnings("ignore")

import streamlit as st
from dotenv import load_dotenv
load_dotenv()

import os
import time
import operator
from typing import Annotated
from typing_extensions import TypedDict
from langchain.chat_models import init_chat_model
from langgraph.graph import StateGraph, START, END
from langgraph.types import Send

st.set_page_config(page_title="Parallel Research Fan-Out")
st.title("Parallel Research Fan-Out")
st.caption("Enter any number of topics — each one is researched in parallel via the Send API, live.")


class ResearchState(TypedDict):
    topics: list[str]
    summaries: Annotated[list[str], operator.add]
    durations: Annotated[list[float], operator.add]
    final_report: str


@st.cache_resource
def build_graph():
    model = init_chat_model(
        os.getenv("MODEL_NAME", "openai/gpt-oss-120b"),
        model_provider="groq",
    )

    def research_topic(state: dict) -> dict:
        topic = state["topic"]
        start = time.time()
        response = model.invoke(f"In 2 sentences, explain: {topic}")
        elapsed = time.time() - start
        return {"summaries": [f"**{topic}**: {response.content}"], "durations": [elapsed]}

    def fan_out(state: ResearchState):
        return [Send("research_topic", {"topic": t}) for t in state["topics"]]

    def compile_report(state: ResearchState) -> dict:
        return {"final_report": "\n\n".join(state["summaries"])}

    builder = StateGraph(ResearchState)
    builder.add_node("research_topic", research_topic)
    builder.add_node("compile_report", compile_report)
    builder.add_conditional_edges(START, fan_out, ["research_topic"])
    builder.add_edge("research_topic", "compile_report")
    builder.add_edge("compile_report", END)

    return builder.compile()


graph = build_graph()

raw = st.text_input("Topics (comma-separated, any number):", placeholder="e.g. black holes, jazz history, CRISPR")
topics = [t.strip() for t in raw.split(",") if t.strip()]

if st.button("🚀 Research All in Parallel", type="primary") and topics:
    total = len(topics)
    progress_bar = st.progress(0, text=f"0/{total} workers done")
    done = 0
    durations = []
    final_report = ""
    wall_start = time.time()

    with st.status(f"Fanning out to {total} parallel workers...", expanded=True) as status:
        for update in graph.stream(
            {"topics": topics, "summaries": [], "durations": [], "final_report": ""},
            stream_mode="updates",
        ):
            if "research_topic" in update:
                done += 1
                summary_line = update["research_topic"]["summaries"][0]
                worker_time = update["research_topic"]["durations"][0]
                durations.append(worker_time)
                topic_name = summary_line.split("**")[1]

                elapsed = time.time() - wall_start
                st.write(f"✅ **{topic_name}** finished — {worker_time:.1f}s (t+{elapsed:.1f}s)")
                progress_bar.progress(done / total, text=f"{done}/{total} workers done")

            elif "compile_report" in update:
                final_report = update["compile_report"]["final_report"]

        status.update(label="✅ All workers finished", state="complete")

    wall_time = time.time() - wall_start
    sequential_estimate = sum(durations)

    st.markdown("### Final Report")
    st.markdown(final_report)

    st.markdown("### Timing — proof it's actually parallel")
    col1, col2, col3 = st.columns(3)
    col1.metric("Parallel wall-clock", f"{wall_time:.1f}s")
    col2.metric("Sequential estimate", f"{sequential_estimate:.1f}s")
    col3.metric("Speedup", f"{sequential_estimate / wall_time:.1f}x")