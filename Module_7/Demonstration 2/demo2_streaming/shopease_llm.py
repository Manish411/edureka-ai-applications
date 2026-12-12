import os

from dotenv import load_dotenv

load_dotenv()


def get_llm(temperature: float = 0.0, max_tokens: int = 600):
    """Build a configured chat model.

    Returns a LangChain chat model exposing .invoke(); the graph code is
    identical whether routing through OpenRouter or native Anthropic.
    """
    openrouter_key = os.environ.get("OPENROUTER_API_KEY")
    anthropic_key = os.environ.get("ANTHROPIC_API_KEY")

    if openrouter_key:
        # OpenRouter is OpenAI-shaped, so use the OpenAI SDK, not the Anthropic one.
        from langchain_openai import ChatOpenAI
        return ChatOpenAI(
            model=os.environ.get("MODEL", "anthropic/claude-sonnet-4.6"),
            temperature=temperature,
            max_tokens=max_tokens,
            api_key=openrouter_key,
            base_url="https://openrouter.ai/api/v1",
        )

    if anthropic_key:
        from langchain_anthropic import ChatAnthropic
        return ChatAnthropic(
            model=os.environ.get("MODEL", "claude-sonnet-4-6"),
            temperature=temperature,
            max_tokens=max_tokens,
            api_key=anthropic_key,
        )

    raise RuntimeError(
        "No API key found. Set OPENROUTER_API_KEY (or ANTHROPIC_API_KEY) "
        "in this demo's .env file (copy .env.example to .env)."
    )