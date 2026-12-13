"""CLI entrypoint for the structured Research Assistant (Module 6, Demo 5)."""

from __future__ import annotations

import argparse

from src.agent import run_research_query


def _print_result(result: dict, show_steps: bool = True) -> None:
    if show_steps and result["steps"]:
        print("-" * 60)
        print(f"TOOL STEPS ({len(result['steps'])})")
        print("-" * 60)
        for idx, step in enumerate(result["steps"], start=1):
            print(f"{idx}. {step['tool']}({step['args']})")
            if step["output_preview"]:
                print(f"   -> {step['output_preview'][:180]}")
    print("=" * 60)
    print("FINAL ANSWER")
    print("=" * 60)
    print(result["answer"])
    print("=" * 60 + "\n")


def main() -> None:
    parser = argparse.ArgumentParser(description="Structured Research Assistant CLI")
    parser.add_argument(
        "-q",
        "--question",
        help="Run a single question non-interactively and exit.",
    )
    parser.add_argument(
        "--hide-steps",
        action="store_true",
        help="Hide tool call trace output.",
    )
    args = parser.parse_args()
    show_steps = not args.hide_steps

    if args.question:
        print(f"\nQuestion: {args.question}\nWorking on it...\n")
        _print_result(run_research_query(args.question), show_steps=show_steps)
        return

    print("Structured Research Assistant (type 'quit' to exit)\n")
    while True:
        try:
            question = input("Ask a question: ").strip()
        except EOFError:
            break
        if question.lower() in ("quit", "exit"):
            print("Goodbye!")
            break
        if not question:
            continue
        print("\nWorking on it...\n")
        _print_result(run_research_query(question), show_steps=show_steps)


if __name__ == "__main__":
    main()
