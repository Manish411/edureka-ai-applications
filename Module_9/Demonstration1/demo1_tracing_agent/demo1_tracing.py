import os
import time
import uuid

from dotenv import load_dotenv
from langsmith import Client, get_current_run_tree, traceable

from shopease_llm import trace_destination, tracing_enabled
from support_agent import build_agent

load_dotenv()

SAMPLE_MESSAGES = [
    "Where is my order SE-4471? It was supposed to arrive Tuesday.",
    "My blender from order SE-2002 stopped working. I opened it 35 days ago — can I get a refund?",
    "I want to return the clearance shoes from SE-3003, they don't fit.",
    "How long will delivery to 560103 take?",
]


@traceable(name="shopease_support_turn")
def answer_customer(agent, message: str, session_id: str) -> dict:
    """One full support turn. Wrapping it in @traceable gives us a single
    parent span per customer message — and a handle on the run itself."""
    result = agent.invoke(
        {"messages": [("user", message)]},
        config={
            "run_name": "shopease_agent",
            "tags": ["module09", "demo1", "support-triage"],
            "metadata": {"session_id": session_id, "channel": "email"},
        },
    )

    run = get_current_run_tree()
    reply = result["messages"][-1].content

    return {
        "reply": reply,
        "run_id": str(run.id) if run else None,
        "trace_url": run.get_url() if run else None,
        "tool_calls": _tool_names(result["messages"]),
    }


def _tool_names(messages) -> list:
    """Pull the names of every tool the agent decided to call."""
    names = []
    for m in messages:
        for call in getattr(m, "tool_calls", None) or []:
            names.append(call["name"])
    return names


def inspect_run(client: Client, run_id: str, retries: int = 6) -> dict:
    """Read a finished run back from LangSmith and report its span metrics.

    Runs are flushed asynchronously, so poll briefly until it appears.
    """
    for attempt in range(retries):
        try:
            run = client.read_run(run_id)
            if run.end_time:
                latency = (run.end_time - run.start_time).total_seconds()
                return {
                    "name": run.name,
                    "latency_s": round(latency, 2),
                    "prompt_tokens": run.prompt_tokens,
                    "completion_tokens": run.completion_tokens,
                    "total_tokens": run.total_tokens,
                    "total_cost": run.total_cost,
                    "error": run.error,
                }
        except Exception:
            pass
        time.sleep(1.5 * (attempt + 1))
    return {"note": "run not yet available — check the LangSmith UI directly"}


def main() -> None:
    if not tracing_enabled():
        print("! LANGSMITH_TRACING is not 'true' — running WITHOUT tracing.")
        print("  Set LANGSMITH_TRACING=true and LANGSMITH_API_KEY in .env to trace.\n")

    print(f"LangSmith agent: {trace_destination()}\n")
    agent = build_agent()
    client = Client() if tracing_enabled() else None
    session_id = f"sess-{uuid.uuid4().hex[:8]}"

    last_run_id = None
    for message in SAMPLE_MESSAGES:
        print("=" * 78)
        print(f"CUSTOMER: {message}")
        out = answer_customer(agent, message, session_id)
        print(f"TOOLS   : {', '.join(out['tool_calls']) or '(none)'}")
        print(f"AGENT   : {out['reply']}")
        if out["trace_url"]:
            print(f"TRACE   : {out['trace_url']}")
            last_run_id = out["run_id"]
        print()

    if client and last_run_id:
        print("=" * 78)
        print("Span metrics for the last run (Topic 4 — latency & token cost):")
        for key, value in inspect_run(client, last_run_id).items():
            print(f"  {key:<20} {value}")

        # Topic 11 — human feedback becomes an RLHF-ready annotation.
        client.create_feedback(
            run_id=last_run_id,
            key="helpfulness",
            score=1.0,
            comment="Correct policy rule cited; concise.",
        )
        print("\nFeedback 'helpfulness' attached to the last run.")

    print("\nOpen https://smith.langchain.com and select the "
          f"'{trace_destination()}' agent environment to inspect the traces.")


if __name__ == "__main__":
    main()

