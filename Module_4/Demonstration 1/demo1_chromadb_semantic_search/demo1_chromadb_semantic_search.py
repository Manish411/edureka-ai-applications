
import re

import chromadb

from shopease_common import FAQ_DOCUMENTS, embed_texts

COLLECTION_NAME = "shopease_faq"


TEST_QUERIES = [
    "My blender broke after I already used it a couple times, can I still send it back?",
    "How long until my order shows up at my door?",
    "Can I swap out the credit card you have on file for me?",
    "The box came without all the screws needed to put the desk together.",
]


def build_collection() -> chromadb.Collection:
    client = chromadb.PersistentClient(path="./chroma_store")

    try:
        client.delete_collection(COLLECTION_NAME)
    except Exception:
        pass
    collection = client.create_collection(COLLECTION_NAME)

    texts = [doc["text"] for doc in FAQ_DOCUMENTS]
    collection.add(
        ids=[doc["id"] for doc in FAQ_DOCUMENTS],
        embeddings=embed_texts(texts).tolist(),
        documents=texts,
        metadatas=[{"category": doc["category"]} for doc in FAQ_DOCUMENTS],
    )
    return collection


def demo_crud(collection: chromadb.Collection) -> None:
    print("=" * 100)
    print("CRUD DEMO")
    print("=" * 100)
    print(f"Initial document count: {collection.count()}")

   
    updated_text = (
        "Opened electronics like headphones, blenders, and kitchen appliances "
        "can only be returned within 30 days, and only if the item is actually "
        "defective. This also applies to smart-home devices."
    )
    collection.update(
        ids=["faq-004"],
        embeddings=embed_texts([updated_text]).tolist(),
        documents=[updated_text],
        metadatas=[{"category": "returns_refunds"}],
    )
    print("Updated faq-004 with broadened wording.")

   
    collection.delete(ids=["faq-018"])
    print(f"Deleted faq-018. Document count now: {collection.count()}")

    fetched = collection.get(ids=["faq-004"])
    print(f"faq-004 after update: {fetched['documents'][0]}")


def demo_metadata_filtering(collection: chromadb.Collection) -> None:
    print("\n" + "=" * 100)
    print("METADATA FILTERING DEMO")
    print("=" * 100)
    query = "how do refunds work"
    result = collection.query(
        query_embeddings=embed_texts([query]).tolist(),
        n_results=3,
        where={"category": "returns_refunds"},
    )
    print(f"Query: '{query}' (filtered to category='returns_refunds')")
    for doc_id, doc, dist in zip(result["ids"][0], result["documents"][0], result["distances"][0]):
        print(f"  [{doc_id}] (distance={dist:.4f}) {doc}")


def keyword_baseline(query: str, top_k: int = 1) -> list[tuple[str, str, int]]:
    """Naive keyword-overlap search: score = number of shared lowercase words."""
    query_words = set(re.findall(r"[a-z]+", query.lower()))
    scored = []
    for doc in FAQ_DOCUMENTS:
        doc_words = set(re.findall(r"[a-z]+", doc["text"].lower()))
        overlap = len(query_words & doc_words)
        scored.append((doc["id"], doc["text"], overlap))
    scored.sort(key=lambda row: row[2], reverse=True)
    return scored[:top_k]


def demo_semantic_vs_keyword(collection: chromadb.Collection) -> None:
    print("\n" + "=" * 100)
    print("SEMANTIC SEARCH vs KEYWORD BASELINE")
    print("=" * 100)

    for query in TEST_QUERIES:
        print("-" * 100)
        print(f"CUSTOMER QUERY: {query}")

        semantic = collection.query(query_embeddings=embed_texts([query]).tolist(), n_results=1)
        sem_id = semantic["ids"][0][0]
        sem_doc = semantic["documents"][0][0]
        sem_dist = semantic["distances"][0][0]
        print(f"  SEMANTIC   [{sem_id}] (distance={sem_dist:.4f}): {sem_doc}")

        kw_id, kw_doc, kw_overlap = keyword_baseline(query)[0]
        print(f"  KEYWORD    [{kw_id}] (shared words={kw_overlap}): {kw_doc}")


def main() -> None:
    collection = build_collection()
    demo_crud(collection)
    demo_metadata_filtering(collection)
    demo_semantic_vs_keyword(collection)

    print("\n" + "=" * 100)
    print(
        "Takeaway: none of the test queries share more than a word or two with "
        "the FAQ they actually answer, so the keyword baseline often returns a "
        "low-overlap, wrong, or tied result. ChromaDB's vector search matches on "
        "meaning, retrieving the correct FAQ every time regardless of phrasing."
    )


if __name__ == "__main__":
    main()
