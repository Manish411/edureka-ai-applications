import os

from dotenv import load_dotenv
from langchain_anthropic import ChatAnthropic
from langchain_groq import ChatGroq

load_dotenv(override=True)

_PLACEHOLDERS = ("REPLACE_WITH", "sk-or-v1-...", "your_")


def _valid_key(name: str) -> str | None:
    val = os.environ.get(name, "").strip()
    if not val or any(p in val for p in _PLACEHOLDERS):
        return None
    return val


def langsmith_configured() -> bool:
    """Return True when a real LANGSMITH_API_KEY is configured."""
    return _valid_key("LANGSMITH_API_KEY") is not None


if not langsmith_configured():
    os.environ["LANGSMITH_TRACING"] = "false"

MODEL = os.environ.get("MODEL_NAME") or os.environ.get("MODEL") or "openai/gpt-oss-120b"


def get_llm(temperature: float = 0.0, max_tokens: int = 600):
    """Build a chat model client from Groq, Anthropic, or OpenRouter in .env."""
    groq_key = _valid_key("GROQ_API_KEY")
    if groq_key:
        return ChatGroq(
            model=MODEL,
            temperature=temperature,
            max_tokens=max(max_tokens, 1024),
            max_retries=6,
            api_key=groq_key,
        )

    api_key = _valid_key("ANTHROPIC_API_KEY") or _valid_key("OPENROUTER_API_KEY")
    if not api_key:
        raise RuntimeError(
            "No API key found. Set GROQ_API_KEY, ANTHROPIC_API_KEY, or OPENROUTER_API_KEY in .env"
        )

    kwargs = dict(
        model=os.environ.get("MODEL", "claude-sonnet-4-6"),
        temperature=temperature,
        max_tokens=max_tokens,
        api_key=api_key,
    )

    base_url = os.environ.get("ANTHROPIC_BASE_URL")
    if base_url:
        kwargs["base_url"] = base_url

    return ChatAnthropic(**kwargs)


def tracing_enabled() -> bool:
    """True when LangSmith tracing is switched on and keyed."""
    return (
        os.environ.get("LANGSMITH_TRACING", "").lower() == "true"
        and langsmith_configured()
    )


def project_name() -> str:
    return os.environ.get("LANGSMITH_PROJECT", "shopease-evaluation")
