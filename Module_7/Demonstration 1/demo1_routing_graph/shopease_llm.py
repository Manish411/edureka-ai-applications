import os
from dotenv import load_dotenv
from langchain_openai import ChatOpenAI

load_dotenv()

def get_llm(temperature: float = 0.0, max_tokens: int = 600):
    openrouter_key = os.environ.get("OPENROUTER_API_KEY")
    if openrouter_key:
        return ChatOpenAI(
            model=os.environ.get("MODEL", "anthropic/claude-sonnet-4.6"),
            temperature=temperature,
            max_tokens=max_tokens,
            api_key=openrouter_key,
            base_url="https://openrouter.ai/api/v1",
        )
    # native Anthropic fallback
    from langchain_anthropic import ChatAnthropic
    return ChatAnthropic(
        model=os.environ.get("MODEL", "claude-sonnet-4-6"),
        temperature=temperature,
        max_tokens=max_tokens,
        api_key=os.environ["ANTHROPIC_API_KEY"],
    )