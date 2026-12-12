"""LangChain agent wiring and step-trace extraction for the Research Assistant."""

from __future__ import annotations

from functools import lru_cache
from typing import Any

from langchain.agents import create_agent
from langchain_groq import ChatGroq

from src.config import get_settings
from src.prompts import RESEARCH_SYSTEM_PROMPT
from src.tools import RESEARCH_TOOLS


@lru_cache(maxsize=1)
def build_research_agent():
    """Construct and cache the Groq-backed tool-calling research agent."""
    settings = get_settings()
    model = ChatGroq(
        model=settings.model_name,
        api_key=settings.groq_api_key,
        temperature=0,
    )
    return create_agent(
        model=model,
        tools=RESEARCH_TOOLS,
        system_prompt=RESEARCH_SYSTEM_PROMPT,
    )


def extract_tool_trace(messages: list[Any]) -> list[dict[str, Any]]:
    """Pair AI tool_calls with their corresponding ToolMessage results for UI/CLI display."""
    outputs_by_id: dict[str, str] = {}
    for msg in messages:
        tool_call_id = getattr(msg, "tool_call_id", None)
        if tool_call_id:
            outputs_by_id[tool_call_id] = str(getattr(msg, "content", ""))

    trace: list[dict[str, Any]] = []
    for msg in messages:
        for call in getattr(msg, "tool_calls", None) or []:
            call_id = call.get("id", "")
            raw_output = outputs_by_id.get(call_id, "")
            preview = raw_output[:400] + ("..." if len(raw_output) > 400 else "")
            trace.append(
                {
                    "tool": call.get("name", "unknown"),
                    "args": call.get("args", {}),
                    "output_preview": preview,
                }
            )
    return trace


def run_research_query(question: str) -> dict[str, Any]:
    """Run one user question through the agent and return answer + tool call trace."""
    cleaned = question.strip()
    if not cleaned:
        raise ValueError("Question cannot be empty.")

    result = build_research_agent().invoke(
        {"messages": [{"role": "user", "content": cleaned}]}
    )
    messages = result.get("messages", [])
    answer = str(messages[-1].content) if messages else ""
    return {
        "question": cleaned,
        "answer": answer,
        "steps": extract_tool_trace(messages),
    }
