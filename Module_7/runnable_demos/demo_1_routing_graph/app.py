import streamlit as st

from triage_graph import graph

SAMPLES = [
    "Where is my order SE-4471? It was due Tuesday.",
    "My blender stopped working; I opened it 35 days ago. Can I get a refund?",
    "The package arrived soaked and the box was crushed.",
]

st.set_page_config(page_title="ShopEase Triage Router", page_icon="🧭")
st.title("Demo 1 — Conditional Routing Graph")

with st.sidebar:
    st.header("Message")
    choice = st.selectbox("Pick a sample", ["(type my own)"] + SAMPLES)
    custom = st.text_area("...or type your own", height=120)

message = custom.strip() if choice == "(type my own)" else choice

if st.button("Route message", type="primary") and message:
    try:
        result = graph.invoke({"message": message, "category": "", "reply": ""})
        st.subheader("Classifier")
        st.info(f"Category: **{result['category']}**")
        st.subheader("Specialist reply")
        st.success(result["reply"])
        with st.expander("Raw final state"):
            st.json(result)
    except Exception as exc:  # noqa: BLE001
        st.error(f"Graph run failed: {exc}")
