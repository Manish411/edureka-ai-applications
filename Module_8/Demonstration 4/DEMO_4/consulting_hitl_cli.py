"""Interactive CLI for the Human-in-the-Loop Consulting Workflow (Module 8, Demo 4B)."""

from __future__ import annotations

import argparse
import uuid

from langgraph.types import Command

from consulting_graph import DEFAULT_QUESTION
from consulting_hitl_graph import build_hitl_graph, initial_hitl_state


def main() -> None:
    parser = argparse.ArgumentParser(description="Human-in-the-Loop 4-Agent Consulting CLI")
    parser.add_argument("-q", "--question", default=DEFAULT_QUESTION, help="Client question.")
    args = parser.parse_args()

    graph = build_hitl_graph()
    config = {"configurable": {"thread_id": str(uuid.uuid4())}}

    print("=" * 76)
    print("CLIENT QUESTION (HUMAN-IN-THE-LOOP CONSULTING WORKFLOW)")
    print("=" * 76)
    print(args.question)
    print("\nRunning Researcher -> Analyst -> Critic -> Human Review Gate...\n")

    result = graph.invoke(initial_hitl_state(args.question), config)

    while "__interrupt__" in result:
        payload = result["__interrupt__"][0].value
        print("-" * 76)
        print(f"ANALYST DRAFT (Round {payload['revision_count']})")
        print("-" * 76)
        print(payload["analysis_draft"][:1200] + ("..." if len(payload["analysis_draft"]) > 1200 else ""))
        print()
        print("-" * 76)
        print(
            f"CRITIC ADVISORY REVIEW — Score: {payload['critic_score']}/10 | "
            f"Suggested: {payload['critic_suggestion'].upper()}"
        )
        print("-" * 76)
        print(payload["critic_feedback"])
        print("=" * 76)

        choice = input("Human decision — type 'approve' or 'revise': ").strip().lower()
        notes = ""
        if choice not in ("approve", "approved", "yes", "y"):
            notes = input("Optional instructions for Analyst (or Enter to use Critic feedback): ").strip()

        print("\nResuming graph with Command(resume=...)...\n")
        result = graph.invoke(Command(resume={"decision": choice, "notes": notes}), config)

    print("=" * 76)
    print("FINAL CLIENT-READY REPORT (HUMAN APPROVED)")
    print("=" * 76)
    print(result["final_report"])
    print("=" * 76)


if __name__ == "__main__":
    main()
