from __future__ import annotations

from pathlib import Path
import hashlib
from functools import lru_cache

import chromadb
from langchain_chroma import Chroma
from langchain_core.documents import Document
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_huggingface import HuggingFaceEmbeddings
from dotenv import load_dotenv

load_dotenv()
ROOT = Path(__file__).parent
DATA_DIR = ROOT / "data"
DB_DIR = ROOT / "chroma_store"
COLLECTION_NAME = "shopease_module6_rag"
EMBEDDING_MODEL = "sentence-transformers/all-MiniLM-L6-v2"


@lru_cache(maxsize=1)
def get_embeddings() -> HuggingFaceEmbeddings:
    """Load the local sentence embedding model used for indexing and queries."""
    return HuggingFaceEmbeddings(
        model_name=EMBEDDING_MODEL,
        model_kwargs={"device": "cpu"},
        encode_kwargs={"normalize_embeddings": True},
    )


def load_source_documents() -> list[Document]:
    documents = []
    for path in sorted(DATA_DIR.glob("*.md")):
        documents.append(
            Document(
                page_content=path.read_text(encoding="utf-8"),
                metadata={"source": path.name, "document_type": path.stem},
            )
        )
    return documents


def build_vector_store(reset: bool = True) -> int:
    sources = load_source_documents()
    if not sources:
        raise RuntimeError(f"No Markdown source documents found in {DATA_DIR}")

    splitter = RecursiveCharacterTextSplitter(
        chunk_size=420,
        chunk_overlap=70,
        add_start_index=True,
        separators=["\n## ", "\n", ". ", " ", ""],
    )
    chunks = splitter.split_documents(sources)
    ids = [
        hashlib.sha256(
            f"{doc.metadata['source']}:{doc.metadata['start_index']}:{doc.page_content}".encode("utf-8")
        ).hexdigest()
        for doc in chunks
    ]

    client = chromadb.PersistentClient(path=str(DB_DIR))
    if reset:
        try:
            client.delete_collection(COLLECTION_NAME)
        except Exception:
            pass
    store = Chroma(
        client=client,
        collection_name=COLLECTION_NAME,
        embedding_function=get_embeddings(),
        collection_metadata={"hnsw:space": "cosine"},
    )
    store.add_documents(chunks, ids=ids)
    return len(chunks)


if __name__ == "__main__":
    count = build_vector_store(reset=True)
    print(f"Indexed {count} chunks from {len(load_source_documents())} source files.")
    print(f"Vector store: {DB_DIR}")
