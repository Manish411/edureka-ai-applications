import streamlit as st
from rag_graph import SCORE_THRESHOLD, answer_question

st.set_page_config(page_title="ShopEase Policy RAG", page_icon="📚", layout="wide")
st.title("ShopEase Policy Assistant — RAG with LangGraph")
st.caption("Question → vector retrieval → evidence check → grounded answer (or abstain)")

question = st.text_input(
    "Ask a question about ShopEase policies",
    placeholder="My opened headphones stopped working after 20 days. Can I return them?",
)
if st.button("Search knowledge base", type="primary", disabled=not question.strip()):
    with st.spinner("Retrieving policy passages and generating a grounded answer..."):
        try:
            result = answer_question(question.strip())
            st.markdown("### Answer")
            st.write(result["answer"])
            st.caption(
                f"LangGraph route: **{result.get('route', 'unknown')}** · "
                f"Best retrieval score: **{result.get('max_score', 0.0):.3f}** · "
                f"Evidence threshold: **{SCORE_THRESHOLD:.2f}**"
            )
            with st.expander(f"Retrieved evidence ({len(result.get('retrieved', []))} chunks)"):
                for i, item in enumerate(result.get("retrieved", []), start=1):
                    st.markdown(
                        f"**{i}. {item['source']}** · score `{item['score']:.3f}` · "
                        f"chunk offset `{item['chunk']}`"
                    )
                    st.write(item["text"])
                    if i < len(result.get("retrieved", [])):
                        st.divider()
        except Exception as exc:
            st.error(f"The RAG demo could not answer: {exc}")

with st.expander("What happens behind the scenes?"):
    st.markdown(
        "1. `ingest.py` splits policy documents into overlapping chunks and embeds them.\n"
        "2. Chroma stores the vectors and source metadata locally.\n"
        "3. The LangGraph `retrieve` node finds relevant chunks.\n"
        "4. A conditional edge sends weak/no evidence to `abstain`; sufficient evidence goes to `generate`.\n"
        "5. LangChain formats the prompt for Groq, which answers from the retrieved context and cites source files."
    )
