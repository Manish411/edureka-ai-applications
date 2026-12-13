import streamlit as st
from langchain_chroma import Chroma

from shopease_common import COLLECTION_NAME, get_embeddings, PERSIST_DIRECTORY
from demo2_rag_cli import build_chain, TEST_QUESTIONS


st.set_page_config(
    page_title="ShopEase RAG",
    page_icon="\U0001F4C4",
)

st.title("ShopEase Policy Assistant")
st.caption("Demo 2 -- RAG pipeline over a PDF knowledge base")


@st.cache_resource
def load_rag_resources():
    """Load the Chroma vector store, retriever, and RAG chain once.

    Streamlit reruns the script whenever the user interacts with the app.
    Caching these resources prevents Chroma from being repeatedly created
    and destroyed during reruns.
    """
    vector_store = Chroma(
        collection_name=COLLECTION_NAME,
        persist_directory=PERSIST_DIRECTORY,
        embedding_function=get_embeddings(),
    )

    retriever = vector_store.as_retriever(
        search_kwargs={"k": 4}
    )

    chain = build_chain(retriever)

    return vector_store, retriever, chain


try:
    vector_store, retriever, chain = load_rag_resources()
except Exception as exc:
    st.error(f"Failed to load the RAG knowledge base: {exc}")
    st.info(
        "Make sure you have already run `python ingest.py` and that the "
        "`chroma_kb` folder exists."
    )
    st.stop()


with st.sidebar:
    st.header("Ask a question")

    choice = st.radio(
        "Sample questions",
        TEST_QUESTIONS + ["Type my own..."],
    )

    if choice == "Type my own...":
        question = st.text_input(
            "Your question",
            placeholder="Enter a ShopEase policy question...",
        )
    else:
        question = choice


if question and question.strip():
    question = question.strip()

    try:
        with st.spinner("Searching the ShopEase policy knowledge base..."):
            hits = retriever.invoke(question)

        st.subheader("Retrieved policy excerpts")

        if hits:
            for index, hit in enumerate(hits, start=1):
                source = hit.metadata.get("source", "unknown")
                page = hit.metadata.get("page")

                if page is not None:
                    label = f"{index}. {source} - Page {page + 1}"
                else:
                    label = f"{index}. {source}"

                with st.expander(label):
                    st.write(hit.page_content)
        else:
            st.warning("No relevant policy excerpts were retrieved.")

        with st.spinner("Generating a policy-grounded answer..."):
            answer = chain.invoke(question)

        st.subheader("Answer")

        lowered = answer.lower()

        out_of_scope_phrases = [
            "not covered",
            "isn't covered",
            "is not covered",
            "not contained",
            "cannot determine",
        ]

        if any(phrase in lowered for phrase in out_of_scope_phrases):
            st.warning(answer)
            st.caption(
                "Out-of-scope: the answer was not found in the PDF "
                "knowledge base."
            )
        else:
            st.success(answer)

    except Exception as exc:
        st.error(f"Unable to process the question: {exc}")
        st.info(
            "Check that the vector database was created successfully, "
            "the API key is valid, and all required packages are installed."
        )
else:
    st.info("Select a sample question or type your own question in the sidebar.")
