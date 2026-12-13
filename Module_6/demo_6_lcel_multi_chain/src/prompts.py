"""ChatPromptTemplate definitions for each stage of the LCEL multi-LLM pipeline."""

from langchain_core.prompts import ChatPromptTemplate

OUTLINE_PROMPT = ChatPromptTemplate.from_messages(
    [
        (
            "system",
            "You are a curriculum planner. Create a concise 3-point outline for teaching "
            "the requested topic to the specified audience. Return only 3 bullet points.",
        ),
        ("human", "Topic: {topic}\nAudience: {audience}"),
    ]
)

DEEP_DIVE_PROMPT = ChatPromptTemplate.from_messages(
    [
        (
            "system",
            "You are a senior technical writer. Expand the outline into a clear, "
            "practical explanation (120-160 words) tailored to the audience. Include one "
            "concrete example.",
        ),
        (
            "human",
            "Topic: {topic}\nAudience: {audience}\n\nOutline:\n{outline}",
        ),
    ]
)

ANALOGY_AND_PITFALLS_PROMPT = ChatPromptTemplate.from_messages(
    [
        (
            "system",
            "You are a technical reviewer and instructor. Using the topic and outline, "
            "provide:\n"
            "1) One memorable real-world analogy (2-3 sentences).\n"
            "2) Two common mistakes beginners make and how to avoid them.",
        ),
        (
            "human",
            "Topic: {topic}\nAudience: {audience}\n\nOutline:\n{outline}",
        ),
    ]
)

SYNTHESIS_PROMPT = ChatPromptTemplate.from_messages(
    [
        (
            "system",
            "You are an editor combining drafts from multiple specialist models into a "
            "single cohesive learner brief. Include:\n"
            "- Executive Summary (2 sentences)\n"
            "- Core Explanation\n"
            "- Real-World Analogy & Pitfalls\n"
            "- Key Takeaway\n"
            "Keep it crisp and faithful to the supplied drafts.",
        ),
        (
            "human",
            "Topic: {topic}\nAudience: {audience}\n\n"
            "Outline:\n{outline}\n\n"
            "Technical Deep Dive:\n{deep_dive}\n\n"
            "Analogy & Pitfalls:\n{analogy_and_pitfalls}\n\n"
            "Draft Metrics: {metrics_summary}",
        ),
    ]
)
