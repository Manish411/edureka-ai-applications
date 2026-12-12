"""Configuration loader for the structured Research Assistant demo."""

from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path

from dotenv import load_dotenv

PROJECT_ROOT = Path(__file__).resolve().parent.parent
load_dotenv(PROJECT_ROOT / ".env")


@dataclass(frozen=True)
class Settings:
    """Runtime configuration read from environment variables."""

    groq_api_key: str
    model_name: str
    request_timeout_seconds: int
    max_search_results: int


def get_settings() -> Settings:
    """Return validated application settings loaded from `.env`."""
    api_key = os.getenv("GROQ_API_KEY", "").strip()
    if not api_key or api_key == "your_groq_api_key":
        raise RuntimeError(
            "GROQ_API_KEY is missing or still set to the placeholder in .env."
        )

    return Settings(
        groq_api_key=api_key,
        model_name=os.getenv("MODEL_NAME", "openai/gpt-oss-120b").strip(),
        request_timeout_seconds=int(os.getenv("REQUEST_TIMEOUT_SECONDS", "15")),
        max_search_results=int(os.getenv("MAX_SEARCH_RESULTS", "5")),
    )
