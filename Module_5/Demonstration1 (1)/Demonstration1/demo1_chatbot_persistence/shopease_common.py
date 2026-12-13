import os

from dotenv import load_dotenv
from langchain_groq import ChatGroq

load_dotenv()

MODEL = os.environ.get("MODEL_NAME", "qwen/qwen3.8-27b")



def get_llm(temperature: float = 0.0) -> ChatGroq:
    """Create the Groq chat model used to generate demo responses."""
    api_key = os.environ.get("GROQ_API_KEY")
    if not api_key:
        raise RuntimeError("No GROQ_API_KEY found. Add it to Module_5/.env.")
    return ChatGroq(model=MODEL, temperature=temperature, api_key=api_key)


