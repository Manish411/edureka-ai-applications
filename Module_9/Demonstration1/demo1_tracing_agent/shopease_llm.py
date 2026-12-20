import os

from dotenv import load_dotenv
from langchain_anthropic import ChatAnthropic
from langchain_groq import ChatGroq

load_dotenv(override=True)

_PLACEHOLDERS = ("REPLACE_WITH", "sk-or-v1-...", "your_")


def _valid_key(name: str) -> str | None:
    val = os.getenv(name, "").strip()
    if not val or any(p in val for p in _PLACEHOLDERS):
        return None
    return val


def langsmith_configured() -> bool:
    """Return True when a real LANGSMITH_API_KEY is configured."""
    return _valid_key("LANGSMITH_API_KEY") is not None


if not langsmith_configured():
    os.environ["LANGSMITH_TRACING"] = "false"


def get_llm(
    temperature: float = 0.0,
    max_tokens: int = 600,
):
    """Create a chat model client using Groq, OpenRouter, or native Anthropic."""
    groq_key = _valid_key("GROQ_API_KEY")
    if groq_key:
        model = os.getenv("MODEL_NAME") or os.getenv("MODEL") or "openai/gpt-oss-120b"
        return ChatGroq(
            model=model,
            temperature=temperature,
            max_tokens=max(max_tokens, 1024),
            max_retries=6,
            api_key=groq_key,
        )

    openrouter_key = _valid_key("OPENROUTER_API_KEY")
    if openrouter_key:
        model = os.getenv("MODEL", "anthropic/claude-sonnet-4.6")
        return ChatAnthropic(
            model=model,
            temperature=temperature,
            max_tokens=max_tokens,
            api_key=openrouter_key,
            base_url=os.getenv("ANTHROPIC_BASE_URL", "https://openrouter.ai/api"),
        )

    anthropic_key = _valid_key("ANTHROPIC_API_KEY")
    if anthropic_key:
        model = os.getenv("MODEL", "claude-sonnet-4-6")
        return ChatAnthropic(
            model=model,
            temperature=temperature,
            max_tokens=max_tokens,
            api_key=anthropic_key,
        )

    raise RuntimeError(
        "No API key found. Set GROQ_API_KEY, OPENROUTER_API_KEY, or "
        "ANTHROPIC_API_KEY in the .env file."
    )


def tracing_enabled() -> bool:
    """Return True when LangSmith tracing is enabled and keyed."""
    return (
        os.getenv("LANGSMITH_TRACING", "").strip().lower() == "true"
        and langsmith_configured()
    )


def trace_destination() -> str:
    """Return the configured LangSmith agent destination."""
    agent_id = os.getenv("LANGSMITH_AGENT_ID", "trial")
    environment = os.getenv("LANGSMITH_AGENT_ENVIRONMENT", "local")
    return f"{agent_id} / {environment}"


