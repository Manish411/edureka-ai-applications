"""Shared LLM factory for Module 7 runnable demos (Groq primary, optional OpenRouter/Anthropic)."""

import os

from dotenv import load_dotenv

load_dotenv()


def get_llm(temperature: float = 0.0, max_tokens: int = 600):
    """Build a configured chat model exposing .invoke() and streaming."""
    groq_key = os.environ.get("GROQ_API_KEY", "").strip()
    if groq_key and groq_key != "your_groq_api_key":
        from langchain_groq import ChatGroq

        return ChatGroq(
            model=os.environ.get("MODEL_NAME", "openai/gpt-oss-120b"),
            temperature=temperature,
            max_tokens=max_tokens,
            api_key=groq_key,
        )

    openrouter_key = os.environ.get("OPENROUTER_API_KEY", "").strip()
    if openrouter_key and not openrouter_key.startswith("sk-or-v1-your"):
        from langchain_openai import ChatOpenAI

        return ChatOpenAI(
            model=os.environ.get("MODEL", "anthropic/claude-sonnet-4.6"),
            temperature=temperature,
            max_tokens=max_tokens,
            api_key=openrouter_key,
            base_url="https://openrouter.ai/api/v1",
        )

    anthropic_key = os.environ.get("ANTHROPIC_API_KEY", "").strip()
    if anthropic_key:
        from langchain_anthropic import ChatAnthropic

        return ChatAnthropic(
            model=os.environ.get("MODEL", "claude-sonnet-4-6"),
            temperature=temperature,
            max_tokens=max_tokens,
            api_key=anthropic_key,
        )

    raise RuntimeError(
        "No valid API key found. Set GROQ_API_KEY in this demo's .env file "
        "(copy .env.example to .env)."
    )
