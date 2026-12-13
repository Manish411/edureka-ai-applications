from langchain_chroma import Chroma
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser
from langchain_core.runnables import RunnablePassthrough

from shopease_common import COLLECTION_NAME, get_llm, get_embeddings, PERSIST_DIRECTORY

RAG_SYSTEM_PROMPT = (
    "Answer ONLY using the ShopEase policy excerpts below. If the answer is "
    "not contained in them, say clearly that it isn't covered by ShopEase's "
    "policies -- never guess.\n\nPolicy excerpts:\n{context}"
)

PROMPT = ChatPromptTemplate.from_messages(
    [
        ("system", RAG_SYSTEM_PROMPT),
        ("human", "{question}"),
    ]
)

TEST_QUESTIONS = [
    "My order is 35 days late and never showed up -- what can I do?",
    "My blender stopped working after two months, is that covered?",
    "Do you offer gift wrapping on orders?",  # deliberately out of scope
]


def format_docs(docs) -> str:
    return "\n\n".join(
        f"[{d.metadata.get('source', 'unknown')}] {d.page_content}" for d in docs
    )


def build_chain(retriever):
    return (
        {"context": retriever | format_docs, "question": RunnablePassthrough()}
        | PROMPT
        | get_llm()
        | StrOutputParser()
    )


def main():
    vector_store = Chroma(
        collection_name=COLLECTION_NAME,
        persist_directory=PERSIST_DIRECTORY, embedding_function=get_embeddings()
    )
    retriever = vector_store.as_retriever(search_kwargs={"k": 4})
    chain = build_chain(retriever)

    for question in TEST_QUESTIONS:
        print("=" * 70)
        print(f"Q: {question}")

        hits = retriever.invoke(question)
        print(f"\nRetrieved {len(hits)} chunk(s):")
        for hit in hits:
            source = hit.metadata.get("source", "unknown")
            snippet = hit.page_content.replace("\n", " ")[:120]
            print(f"  - [{source}] {snippet}...")

        answer = chain.invoke(question)
        print(f"\nA: {answer}\n")


if __name__ == "__main__":
    main()
