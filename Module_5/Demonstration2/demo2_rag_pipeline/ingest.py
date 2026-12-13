from pathlib import Path

from langchain_community.document_loaders import PyPDFLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_chroma import Chroma

from shopease_common import COLLECTION_NAME, get_embeddings, PERSIST_DIRECTORY

KNOWLEDGE_BASE_DIR = Path(__file__).parent / "knowledge_base"
PDF_FILES = [
    "returns_and_refunds.pdf",
    "shipping_and_delivery.pdf",
    "warranty_and_repairs.pdf",
]


def load_documents():
    docs = []
    for filename in PDF_FILES:
        path = KNOWLEDGE_BASE_DIR / filename
        loaded = PyPDFLoader(str(path)).load()
        for doc in loaded:
            # PyPDFLoader already sets metadata["source"] to the full file
            # path -- normalize it to just the filename so it reads cleanly
            # in citations later.
            doc.metadata["source"] = filename
        docs.extend(loaded)
    return docs


def main():
    print("Loading PDFs...")
    docs = load_documents()
    print(f"  loaded {len(docs)} page(s) from {len(PDF_FILES)} document(s)")

    print("Splitting into chunks...")
    splitter = RecursiveCharacterTextSplitter(chunk_size=500, chunk_overlap=75)
    chunks = splitter.split_documents(docs)
    print(f"  produced {len(chunks)} chunk(s)")

    print("Embedding and persisting to Chroma...")
    vector_store = Chroma(
        collection_name=COLLECTION_NAME,
        persist_directory=PERSIST_DIRECTORY,
        embedding_function=get_embeddings(),
    )
    # Reset the demo collection so rerunning ingestion never duplicates chunks.
    vector_store.reset_collection()
    vector_store.add_documents(chunks)
    print(f"Done. Vector store persisted to {PERSIST_DIRECTORY}")


if __name__ == "__main__":
    main()
