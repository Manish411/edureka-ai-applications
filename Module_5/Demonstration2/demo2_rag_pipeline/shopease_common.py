import os

from dotenv import load_dotenv
from langchain_groq import ChatGroq
from langchain_huggingface import HuggingFaceEmbeddings

load_dotenv()

MODEL = os.environ.get("MODEL_NAME", "qwen/qwen3.8-27b")

EMBEDDING_MODEL = "sentence-transformers/all-MiniLM-L6-v2"


PERSIST_DIRECTORY = "chroma_kb"

# Where ingest.py looks for the policy PDFs.
KNOWLEDGE_BASE_DIR = "knowledge_base"

COLLECTION_NAME = "langchain"




def get_llm(temperature: float = 0.0) -> ChatGroq:
    """Create the Groq chat model used to generate demo responses."""
    api_key = os.environ.get("GROQ_API_KEY")
    if not api_key:
        raise RuntimeError("No GROQ_API_KEY found. Add it to Module_5/.env.")
    return ChatGroq(model=MODEL, temperature=temperature, api_key=api_key)


def get_embeddings() -> HuggingFaceEmbeddings:
    """Return the embedding model used for BOTH ingestion and querying.

    Critical: ingest.py and the query path must use the SAME embedder. Embed
    the documents with one model and the questions with another and every
    similarity score is meaningless -- a classic, silent RAG bug.
    """
    return HuggingFaceEmbeddings(
        model_name=EMBEDDING_MODEL,
        encode_kwargs={"normalize_embeddings": True},
    )
