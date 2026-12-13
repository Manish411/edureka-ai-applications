"""Configuration loader for the multi-LLM LCEL chain demo."""

from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path

from dotenv import load_dotenv

PROJECT_ROOT = Path(__file__).resolve().parent.parent
load_dotenv(PROJECT_ROOT / ".env")


@dataclass(frozen=True)
class Settings:
    """Runtime settings for the three-model LCEL pipeline."""

    groq_api_key: str
    fast_model: str
    writer_model: str
    reviewer_model: str


def get_settings() -> Settings:
    """Validate and return environment settings from `.env`."""
    api_key = os.getenv("GROQ_API_KEY", "").strip()
    if not api_key or api_key == "your_groq_api_key":
        raise RuntimeError(
            "GROQ_API_KEY is missing or still set to the placeholder in .env."
        )

    return Settings(
        groq_api_key=api_key,
        fast_model=os.getenv("FAST_MODEL", "openai/gpt-oss-20b").strip(),
        writer_model=os.getenv("WRITER_MODEL", "openai/gpt-oss-120b").strip(),
        reviewer_model=os.getenv("REVIEWER_MODEL", "qwen/qwen3.8-27b").strip(),
    )
