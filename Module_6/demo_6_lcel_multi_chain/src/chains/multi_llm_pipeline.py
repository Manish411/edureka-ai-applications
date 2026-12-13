"""Multi-chain, multi-LLM LCEL pipeline composition.

Pipeline flow:
1. Chain 1 (`fast_llm`):     OUTLINE_PROMPT | fast_llm | StrOutputParser()
2. Chain 2 (`RunnableParallel` with two LLMs):
   - `deep_dive`:            DEEP_DIVE_PROMPT | writer_llm | StrOutputParser()
   - `analogy_and_pitfalls`: ANALOGY_AND_PITFALLS_PROMPT | reviewer_llm | StrOutputParser()
3. Chain 3 (`RunnableLambda`): compute_draft_metrics
4. Chain 4 (`reviewer_llm`):  RunnableLambda(prepare_synthesis_inputs) | SYNTHESIS_PROMPT | reviewer_llm | StrOutputParser()
"""

from __future__ import annotations

from typing import Any

from langchain_core.output_parsers import StrOutputParser
from langchain_core.runnables import (
    Runnable,
    RunnableLambda,
    RunnableParallel,
    RunnablePassthrough,
)

from src.components import (
    ModelBundle,
    build_model_bundle,
    compute_draft_metrics,
    prepare_synthesis_inputs,
)
from src.prompts import (
    ANALOGY_AND_PITFALLS_PROMPT,
    DEEP_DIVE_PROMPT,
    OUTLINE_PROMPT,
    SYNTHESIS_PROMPT,
)


def build_pipeline(models: ModelBundle | None = None) -> Runnable:
    """Compose four reusable LCEL sub-chains into a single Runnable pipeline."""
    bundle = models or build_model_bundle()
    parser = StrOutputParser()

    # Sub-chain 1: Fast model generates a 3-point teaching outline
    outline_chain = OUTLINE_PROMPT | bundle.fast_llm | parser

    # Sub-chain 2a & 2b: Two distinct LLMs run concurrently via RunnableParallel
    deep_dive_chain = DEEP_DIVE_PROMPT | bundle.writer_llm | parser
    analogy_chain = ANALOGY_AND_PITFALLS_PROMPT | bundle.reviewer_llm | parser
    parallel_draft_chain = RunnableParallel(
        deep_dive=deep_dive_chain,
        analogy_and_pitfalls=analogy_chain,
    )

    # Sub-chain 3: Deterministic Python component computes draft word/read metrics
    metrics_chain = RunnableLambda(compute_draft_metrics)

    # Sub-chain 4: Reviewer LLM synthesizes the parallel drafts into one final brief
    synthesis_chain = (
        RunnableLambda(prepare_synthesis_inputs)
        | SYNTHESIS_PROMPT
        | bundle.reviewer_llm
        | parser
    )

    # Compose all stages using RunnablePassthrough.assign + the LCEL pipe operator (|)
    return (
        RunnablePassthrough.assign(outline=outline_chain)
        | RunnablePassthrough.assign(branches=parallel_draft_chain)
        | RunnablePassthrough.assign(metrics=metrics_chain)
        | RunnablePassthrough.assign(final_brief=synthesis_chain)
    )


def run_pipeline(topic: str, audience: str = "software engineers") -> dict[str, Any]:
    """Run the full multi-LLM LCEL pipeline and attach model metadata."""
    cleaned_topic = topic.strip()
    cleaned_audience = audience.strip() or "software engineers"
    if not cleaned_topic:
        raise ValueError("Topic cannot be empty.")

    bundle = build_model_bundle()
    pipeline = build_pipeline(bundle)
    result = pipeline.invoke({"topic": cleaned_topic, "audience": cleaned_audience})
    result["models"] = bundle.model_names
    return result
