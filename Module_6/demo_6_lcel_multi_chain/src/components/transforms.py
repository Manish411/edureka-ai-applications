"""Deterministic Python transform functions wrapped as RunnableLambda components."""

from __future__ import annotations

from typing import Any


def compute_draft_metrics(state: dict[str, Any]) -> dict[str, Any]:
    """Compute word counts and estimated reading time from parallel branch outputs."""
    outline = state.get("outline", "")
    branches = state.get("branches", {})
    deep_dive = branches.get("deep_dive", "")
    analogy = branches.get("analogy_and_pitfalls", "")

    outline_words = len(outline.split())
    deep_dive_words = len(deep_dive.split())
    analogy_words = len(analogy.split())
    total_words = outline_words + deep_dive_words + analogy_words
    read_minutes = max(1, round(total_words / 180))

    return {
        "outline_words": outline_words,
        "deep_dive_words": deep_dive_words,
        "analogy_words": analogy_words,
        "total_draft_words": total_words,
        "estimated_read_minutes": read_minutes,
        "summary": (
            f"{total_words} draft words "
            f"(outline={outline_words}, deep_dive={deep_dive_words}, analogy={analogy_words}), "
            f"~{read_minutes} min read"
        ),
    }


def prepare_synthesis_inputs(state: dict[str, Any]) -> dict[str, str]:
    """Flatten nested state dictionary into the prompt variables expected by SYNTHESIS_PROMPT."""
    branches = state.get("branches", {})
    metrics = state.get("metrics", {})
    return {
        "topic": state["topic"],
        "audience": state["audience"],
        "outline": state["outline"],
        "deep_dive": branches.get("deep_dive", ""),
        "analogy_and_pitfalls": branches.get("analogy_and_pitfalls", ""),
        "metrics_summary": metrics.get("summary", ""),
    }
