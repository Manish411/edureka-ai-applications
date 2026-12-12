import streamlit as st
from research_tools import build_agent

st.set_page_config(page_title="Research Assistant")
st.title("Research Assistant")
st.caption("Ask a question that needs current web information and a calculation.")
question = st.text_input("Your question:", placeholder="Find Japan's population and calculate 2% of it")
if st.button("Ask", type="primary") and question:
    with st.spinner("Searching and calculating..."):
        result = build_agent().invoke({"messages": [{"role": "user", "content": question}]})
        answer = result["messages"][-1].content
    st.markdown("### Answer")
    st.write(answer)
