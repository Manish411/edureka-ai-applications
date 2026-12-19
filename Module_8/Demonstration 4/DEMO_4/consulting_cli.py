"""CLI runner for the 4-Agent Consulting Workflow (Module 8, Demo 4)."""

from __future__ import annotations

import argparse

from consulting_graph import DEFAULT_QUESTION, build_graph, initial_state


def main() -> None:
    parser = argparse.ArgumentParser(description="4-Agent LangGraph Consulting Workflow CLI")
    parser.add_argument(
        "-q",
        "--question",
        default=DEFAULT_QUESTION,
        help="Client consulting question.",
    )
    parser.add_argument(
        "--max-revisions",
        type=int,
        default=2,
        help="Maximum Critic -> Analyst revision loops (default: 2).",
    )
    args = parser.parse_args()

    graph = build_graph()
    state = initial_state(question=args.question, max_revisions=args.max_revisions)

    print("=" * 76)
    print("CLIENT QUESTION")
    print("=" * 76)
    print(state["client_question"])
    print("\nRunning LangGraph workflow (Researcher -> Analyst <-> Critic -> Report)...\n")

    final_report = ""
    for update in graph.stream(state, stream_mode="updates"):
        for node_name, delta in update.items():
            if node_name == "researcher":
                print("-" * 76)
                print("[1] RESEARCHER AGENT — Market Intelligence Collected")
                print("-" * 76)
                print(delta["research_notes"][:900] + ("..." if len(delta["research_notes"]) > 900 else ""))
                print()
            elif node_name == "analyst":
                rnd = delta["revision_count"]
                label = "Initial Analysis Draft" if rnd == 1 else f"Revised Analysis (Revision #{rnd - 1})"
                print("-" * 76)
                print(f"[2] ANALYST AGENT — {label}")
                print("-" * 76)
                print(delta["analysis_draft"][:900] + ("..." if len(delta["analysis_draft"]) > 900 else ""))
                print()
            elif node_name == "critic":
                status = delta["critique_status"].upper()
                score = delta["critique_score"]
                print("-" * 76)
                print(f"[3] CRITIC AGENT — Verdict: {status} (Score: {score}/10)")
                print("-" * 76)
                print(delta["critique_feedback"])
                if delta["critique_status"] == "revise":
                    print("\n  --> Looping back to Analyst Agent for revision...\n")
                else:
                    print("\n  --> Approved! Forwarding to Report Agent...\n")
            elif node_name == "report":
                final_report = delta["final_report"]

    print("=" * 76)
    print("[4] REPORT AGENT — FINAL CLIENT-READY REPORT")
    print("=" * 76)
    print(final_report)
    print("=" * 76)


if __name__ == "__main__":
    main()
