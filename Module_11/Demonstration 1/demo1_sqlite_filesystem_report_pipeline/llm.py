
from __future__ import annotations

import os


# A tool-calling-capable model is REQUIRED — the agent drives every MCP server
# through the model's tool-call interface. These defaults are safe choices.
OPENROUTER_DEFAULT_MODEL = "openai/gpt-4o-mini"
ANTHROPIC_DEFAULT_MODEL = "claude-3-5-sonnet-latest"
GROQ_DEFAULT_MODEL = "llama-3.3-70b-versatile"


def build_llm(temperature: float = 0.0):
    """Return a configured chat model instance ready to hand to create_agent().

    Raises a clear error if no provider key is configured.
    """
    openrouter_key = os.getenv("OPENROUTER_API_KEY")
    anthropic_key = os.getenv("ANTHROPIC_API_KEY")
    groq_key = os.getenv("GROQ_API_KEY")

    if openrouter_key:
        from langchain_openai import ChatOpenAI

        model = os.getenv("OPENROUTER_MODEL", OPENROUTER_DEFAULT_MODEL)
        return ChatOpenAI(
            model=model,
            temperature=temperature,
            api_key=openrouter_key,
            base_url="https://openrouter.ai/api/v1",
        )

    if groq_key:
        from langchain_openai import ChatOpenAI

        model = os.getenv("GROQ_MODEL") or os.getenv("MODEL_NAME") or GROQ_DEFAULT_MODEL
        return ChatOpenAI(
            model=model,
            temperature=temperature,
            api_key=groq_key,
            base_url="https://api.groq.com/openai/v1",
        )

    if anthropic_key:
        from langchain_anthropic import ChatAnthropic

        model = os.getenv("ANTHROPIC_MODEL", ANTHROPIC_DEFAULT_MODEL)
        return ChatAnthropic(model=model, temperature=temperature, api_key=anthropic_key)

    raise RuntimeError(
        "No LLM key found. Set OPENROUTER_API_KEY, GROQ_API_KEY, or ANTHROPIC_API_KEY "
        "in your .env file. Copy .env.example to .env and fill one in."
    )


def active_provider() -> str:
    """Human-readable string describing which provider will be used."""
    if os.getenv("OPENROUTER_API_KEY"):
        model = os.getenv("OPENROUTER_MODEL", OPENROUTER_DEFAULT_MODEL)
        return f"OpenRouter ({model})"
    if os.getenv("GROQ_API_KEY"):
        model = os.getenv("GROQ_MODEL") or os.getenv("MODEL_NAME") or GROQ_DEFAULT_MODEL
        return f"Groq ({model})"
    if os.getenv("ANTHROPIC_API_KEY"):
        model = os.getenv("ANTHROPIC_MODEL", ANTHROPIC_DEFAULT_MODEL)
        return f"Anthropic ({model})"
    return "NONE (no key configured)"
