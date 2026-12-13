import os
from pathlib import Path

from dotenv import load_dotenv
from langchain_groq import ChatGroq
from langchain_huggingface import HuggingFaceEmbeddings

load_dotenv()


MODEL = os.environ.get("MODEL_NAME", "qwen/qwen3.8-27b")

EMBEDDING_MODEL = "sentence-transformers/all-MiniLM-L6-v2"
COLLECTION_NAME = "langchain"


# Current Demo 3 project directory.
PROJECT_DIRECTORY = Path(__file__).resolve().parent

# Module 5 root, which contains Demonstration2 and Demonstration3.
MODULE_DIRECTORY = PROJECT_DIRECTORY.parents[1]


SHARED_PERSIST_DIRECTORY = str(
    MODULE_DIRECTORY
    / "Demonstration2"
    / "demo2_rag_pipeline"
    / "chroma_kb"
)




def get_llm(temperature: float = 0.0) -> ChatGroq:
    """Create the Groq chat model used to generate demo responses."""
    api_key = os.environ.get("GROQ_API_KEY")
    if not api_key:
        raise RuntimeError("No GROQ_API_KEY found. Add it to Module_5/.env.")
    return ChatGroq(model=MODEL, temperature=temperature, api_key=api_key)


def get_embeddings() -> HuggingFaceEmbeddings:
    """Return the embedding model used by the shared Chroma database."""

    return HuggingFaceEmbeddings(
        model_name=EMBEDDING_MODEL,
        model_kwargs={
            "device": "cpu"
        },
        encode_kwargs={
            "normalize_embeddings": True
        },
    )
