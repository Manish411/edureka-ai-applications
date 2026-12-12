import streamlit as st
from langchain_core.messages import HumanMessage

from chat_graph import graph

st.set_page_config(page_title="ShopEase Streaming Triage", page_icon="⚡")
st.title("Demo 2 — Streaming Node-by-Node Output")

message = st.text_input(
    "Customer message",
    "My blender stopped working; I opened it 35 days ago. Can I get a refund?",
)

if st.button("Run (streamed)", type="primary") and message:
    inputs = {"messages": [HumanMessage(content=message)], "category": ""}
    try:
        with st.expander("Node trace (stream_mode='updates')", expanded=True):
            trace = st.empty()
            lines = []
            for chunk in graph.stream(inputs, stream_mode="updates"):
                for node_name, delta in chunk.items():
                    lines.append(f"✓ {node_name} finished")
                    trace.write("\n".join(lines))

        st.subheader("Specialist reply (streamed)")
        placeholder = st.empty()
        buffer = ""
        for token, meta in graph.stream(inputs, stream_mode="messages"):
            if meta.get("langgraph_node") == "respond" and token.content:
                buffer += token.content
                placeholder.markdown(buffer)
    except Exception as exc:  # noqa: BLE001
        st.error(f"Graph run failed: {exc}")
