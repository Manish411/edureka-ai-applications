from pathlib import Path

import chromadb
import streamlit as st
from langchain_chroma import Chroma
from langchain_classic.retrievers.multi_query import MultiQueryRetriever

from demo3_retrieval_comparison_cli import (
    TEST_QUESTIONS,
    answer_with,
    chunk_key,
)
from shopease_common import (
    COLLECTION_NAME,
    SHARED_PERSIST_DIRECTORY,
    get_embeddings,
    get_llm,
)


st.set_page_config(
    page_title="ShopEase Retrieval Comparison",
    page_icon="🔍",
    layout="wide",
)

st.title("Single-Query vs Multi-Query Retrieval")

st.caption(
    "Demo 3 — comparing retrieval strategies "
    "on the same ShopEase knowledge base"
)


def get_collection_name_and_count() -> tuple[str, int]:
    """Find the populated Chroma collection used by Demo 3."""

    database_path = Path(SHARED_PERSIST_DIRECTORY)

    if not database_path.exists():
        raise FileNotFoundError(
            "The Chroma database directory does not exist:\n"
            f"{database_path}\n\n"
            "Run Demo 2 first or correct SHARED_PERSIST_DIRECTORY "
            "in shopease_common.py."
        )

    client = chromadb.PersistentClient(
        path=str(database_path)
    )

    collections = client.list_collections()

    if not collections:
        raise RuntimeError(
            "No Chroma collections were found in the database. "
            "Run Demo 2's ingest.py to populate the shared ShopEase policy database."
        )

    collection_details = []

    for collection_item in collections:
        # Some Chroma versions return collection objects.
        if hasattr(collection_item, "name"):
            collection_name = collection_item.name
        else:
            # Other versions may return collection-name strings.
            collection_name = str(collection_item)

        collection = client.get_collection(
            name=collection_name
        )

        collection_details.append(
            (
                collection_name,
                collection.count(),
            )
        )

    populated_collections = [
        item
        for item in collection_details
        if item[1] > 0
    ]

    if not populated_collections:
        collection_summary = ", ".join(
            f"{name}: {count} chunks"
            for name, count in collection_details
        )

        raise RuntimeError(
            "The Chroma database contains collections, but all "
            "collections are empty.\n\n"
            f"Collections found: {collection_summary}\n\n"
            "Run Demo 2's ingest.py to create the shared knowledge base, or correct"
        )

    # Prefer LangChain's default collection when it contains data.
    for collection_name, count in populated_collections:
        if collection_name == COLLECTION_NAME:
            return collection_name, count

    # Otherwise, select the populated collection with the most chunks.
    populated_collections.sort(
        key=lambda item: item[1],
        reverse=True,
    )

    return populated_collections[0]


@st.cache_resource
def create_retrievers():
    """Create and cache the Chroma retrievers."""

    collection_name, stored_count = (
        get_collection_name_and_count()
    )

    vector_store = Chroma(
        collection_name=collection_name,
        persist_directory=SHARED_PERSIST_DIRECTORY,
        embedding_function=get_embeddings(),
    )

    baseline_retriever = vector_store.as_retriever(
        search_kwargs={
            "k": 4,
        }
    )

    multi_query_retriever = (
        MultiQueryRetriever.from_llm(
            retriever=vector_store.as_retriever(
                search_kwargs={
                    "k": 4,
                }
            ),
            llm=get_llm(),
        )
    )

    return (
        baseline_retriever,
        multi_query_retriever,
        stored_count,
        collection_name,
    )


try:
    (
        baseline_retriever,
        multi_query_retriever,
        stored_count,
        collection_name,
    ) = create_retrievers()

except Exception as error:
    st.error(
        "The retrieval system could not be initialized."
    )

    st.exception(error)

    st.info(
        "Confirm that Demo 2 contains a populated Chroma "
        "knowledge base and that SHARED_PERSIST_DIRECTORY "
        "points to Demo 2's chroma_kb folder."
    )

    st.stop()


with st.sidebar:
    st.header("Retrieval Settings")

    st.write(
        f"Stored chunks: **{stored_count}**"
    )

    st.write(
        f"Collection: **{collection_name}**"
    )

    with st.expander("Database location"):
        st.code(
            SHARED_PERSIST_DIRECTORY,
            language=None,
        )

    st.divider()

    choice = st.radio(
        "Sample questions",
        TEST_QUESTIONS + ["Type my own..."],
    )

    if choice == "Type my own...":
        question = st.text_input(
            "Your question",
            placeholder=(
                "Enter a ShopEase policy question"
            ),
        ).strip()
    else:
        question = choice


if question:
    st.subheader("Customer Question")
    st.write(question)

    with st.spinner(
        "Comparing retrieval strategies..."
    ):
        try:
            baseline_hits = (
                baseline_retriever.invoke(question)
            )

            multi_hits = (
                multi_query_retriever.invoke(question)
            )

        except Exception as error:
            st.error("Retrieval failed.")
            st.exception(error)
            st.stop()

    baseline_keys = {
        chunk_key(document)
        for document in baseline_hits
    }

    multi_keys = {
        chunk_key(document)
        for document in multi_hits
    }

    only_multi = multi_keys - baseline_keys
    overlap = baseline_keys & multi_keys

    st.subheader("Retrieval Summary")

    (
        metric_col1,
        metric_col2,
        metric_col3,
        metric_col4,
    ) = st.columns(4)

    metric_col1.metric(
        "Baseline chunks",
        len(baseline_hits),
    )

    metric_col2.metric(
        "Multi-query chunks",
        len(multi_hits),
    )

    metric_col3.metric(
        "Only multi-query",
        len(only_multi),
    )

    metric_col4.metric(
        "Overlap",
        len(overlap),
    )

    st.divider()

    col1, col2 = st.columns(2)

    with col1:
        st.subheader("Baseline: Single Query")

        if not baseline_hits:
            st.info(
                "No chunks were retrieved by the "
                "single-query strategy."
            )

        for index, hit in enumerate(
            baseline_hits,
            start=1,
        ):
            source = hit.metadata.get(
                "source",
                "unknown",
            )

            page_number = hit.metadata.get(
                "page",
            )

            label = f"Chunk {index} — {source}"

            if page_number is not None:
                label += f" — Page {page_number + 1}"

            with st.expander(
                label,
                expanded=True,
            ):
                st.write(hit.page_content)

                if hit.metadata:
                    st.caption(
                        f"Metadata: {hit.metadata}"
                    )

    with col2:
        st.subheader("Multi-Query")

        if not multi_hits:
            st.info(
                "No chunks were retrieved by the "
                "multi-query strategy."
            )

        for index, hit in enumerate(
            multi_hits,
            start=1,
        ):
            source = hit.metadata.get(
                "source",
                "unknown",
            )

            page_number = hit.metadata.get(
                "page",
            )

            is_new = (
                chunk_key(hit) in only_multi
            )

            label = f"Chunk {index} — {source}"

            if page_number is not None:
                label += f" — Page {page_number + 1}"

            if is_new:
                label += " 🆕"

            with st.expander(
                label,
                expanded=True,
            ):
                st.write(hit.page_content)

                if is_new:
                    st.success(
                        "This chunk was found only by "
                        "multi-query retrieval."
                    )

                if hit.metadata:
                    st.caption(
                        f"Metadata: {hit.metadata}"
                    )

    st.divider()
    st.subheader("Final Answers")

    tab1, tab2 = st.tabs(
        [
            "Baseline Answer",
            "Multi-Query Answer",
        ]
    )

    with tab1:
        if baseline_hits:
            try:
                with st.spinner(
                    "Generating the baseline answer..."
                ):
                    baseline_answer = answer_with(
                        baseline_hits,
                        question,
                    )

                st.write(baseline_answer)

            except Exception as error:
                st.error(
                    "The baseline answer could not "
                    "be generated."
                )
                st.exception(error)

        else:
            st.warning(
                "No policy chunks were retrieved for "
                "the baseline answer."
            )

    with tab2:
        if multi_hits:
            try:
                with st.spinner(
                    "Generating the multi-query answer..."
                ):
                    multi_query_answer = answer_with(
                        multi_hits,
                        question,
                    )

                st.write(multi_query_answer)

            except Exception as error:
                st.error(
                    "The multi-query answer could not "
                    "be generated."
                )
                st.exception(error)

        else:
            st.warning(
                "No policy chunks were retrieved for "
                "the multi-query answer."
            )

else:
    st.info(
        "Select a sample question from the sidebar "
        "or enter your own question."
    )
