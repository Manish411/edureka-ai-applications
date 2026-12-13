"""ChatGroq model factory providing distinct LLMs for different chain roles."""

from __future__ import annotations

from dataclasses import dataclass
from functools import lru_cache

from langchain_core.runnables import Runnable
from langchain_groq import ChatGroq

from src.config import get_settings


@dataclass(frozen=True)
class ModelBundle:
    """Three specialized LLM runnables used across the LCEL pipeline."""

    fast_llm: Runnable
    writer_llm: Runnable
    reviewer_llm: Runnable
    model_names: dict[str, str]


@lru_cache(maxsize=1)
def build_model_bundle() -> ModelBundle:
    """Instantiate the three Groq models configured in `.env`."""
    settings = get_settings()
    return ModelBundle(
        fast_llm=ChatGroq(
            model=settings.fast_model,
            api_key=settings.groq_api_key,
            temperature=0.1,
        ),
        writer_llm=ChatGroq(
            model=settings.writer_model,
            api_key=settings.groq_api_key,
            temperature=0.3,
        ),
        reviewer_llm=ChatGroq(
            model=settings.reviewer_model,
            api_key=settings.groq_api_key,
            temperature=0.2,
        ),
        model_names={
            "fast_llm": settings.fast_model,
            "writer_llm": settings.writer_model,
            "reviewer_llm": settings.reviewer_model,
        },
    )
