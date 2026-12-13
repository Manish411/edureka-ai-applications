"""CLI entrypoint for the Multi-LLM LCEL Chain demo (Module 6, Demo 6)."""

from __future__ import annotations

import argparse

from src.chains import run_pipeline


def _print_stage(title: str, body: str) -> None:
    print("=" * 72)
    print(title)
    print("=" * 72)
    print(body.strip())
    print()


def main() -> None:
    parser = argparse.ArgumentParser(description="Multi-LLM LCEL Chain CLI")
    parser.add_argument(
        "-t",
        "--topic",
        default="LangChain Expression Language (LCEL) and RunnableParallel",
        help="Topic to generate a multi-LLM brief for.",
    )
    parser.add_argument(
        "-a",
        "--audience",
        default="Python backend engineers",
        help="Target learner audience.",
    )
    args = parser.parse_args()

    print(f"\nRunning 4-stage LCEL pipeline for topic: {args.topic!r} (audience: {args.audience!r})...\n")
    result = run_pipeline(args.topic, args.audience)
    models = result["models"]

    _print_stage(f"STAGE 1 · OUTLINE (fast_llm: {models['fast_llm']})", result["outline"])
    _print_stage(
        f"STAGE 2A · TECHNICAL DEEP DIVE [PARALLEL] (writer_llm: {models['writer_llm']})",
        result["branches"]["deep_dive"],
    )
    _print_stage(
        f"STAGE 2B · ANALOGY & PITFALLS [PARALLEL] (reviewer_llm: {models['reviewer_llm']})",
        result["branches"]["analogy_and_pitfalls"],
    )
    _print_stage(
        "STAGE 3 · DETERMINISTIC METRICS (RunnableLambda)",
        result["metrics"]["summary"],
    )
    _print_stage(
        f"STAGE 4 · FINAL SYNTHESIZED BRIEF (reviewer_llm: {models['reviewer_llm']})",
        result["final_brief"],
    )


if __name__ == "__main__":
    main()
