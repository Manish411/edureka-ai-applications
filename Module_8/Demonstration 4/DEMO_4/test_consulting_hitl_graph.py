"""Offline unit tests for the Human-in-the-Loop Consulting Workflow (Module 8, Demo 4B)."""

from types import SimpleNamespace

from langgraph.types import Command

from consulting_graph import CriticReview
from consulting_hitl_graph import build_hitl_graph, initial_hitl_state


class _FakeHITLModel:
    """Deterministic stub recording agent order and echoing human instructions."""

    def __init__(self, critic_decisions: list[CriticReview]):
        self._critic_decisions = list(critic_decisions)
        self.calls: list[str] = []
        self.seen_human_notes: list[str] = []

    def invoke(self, messages):
        sys_text = messages[0].content
        if "Researcher Agent" in sys_text:
            self.calls.append("researcher")
            return SimpleNamespace(content="Evidence: foundry concentration in Taiwan.")
        if "Analyst Agent" in sys_text:
            self.calls.append("analyst")
            self.seen_human_notes.append(messages[1].content)
            if "Human Reviewer instructions" in messages[1].content:
                return SimpleNamespace(content="Revised draft incorporating Critic + Human notes.")
            return SimpleNamespace(content="Initial Analyst draft.")
        if "Report Agent" in sys_text:
            self.calls.append("report")
            return SimpleNamespace(content="# Final Human-Approved Report")
        raise AssertionError(f"Unexpected prompt: {sys_text}")

    def with_structured_output(self, schema):
        assert schema is CriticReview
        parent = self

        class _Reviewer:
            def invoke(self_inner, messages):
                parent.calls.append("critic")
                return parent._critic_decisions.pop(0)

        return _Reviewer()


def test_human_loop_post_critic_can_revise_then_approve():
    fake = _FakeHITLModel(
        [
            CriticReview(status="revise", score=4, feedback="Missing KPIs."),
            CriticReview(status="revise", score=7, feedback="Minor polish suggested."),
        ]
    )
    graph = build_hitl_graph(llm=fake)
    config = {"configurable": {"thread_id": "hitl-test-1"}}

    paused_1 = graph.invoke(initial_hitl_state(), config)
    assert "__interrupt__" in paused_1
    assert paused_1["__interrupt__"][0].value["critic_score"] == 4
    assert fake.calls == ["researcher", "analyst", "critic"]

    # Human sends work back to Analyst with custom notes
    paused_2 = graph.invoke(
        Command(resume={"decision": "revise", "notes": "Add 90-day KPI targets."}),
        config,
    )
    assert "__interrupt__" in paused_2
    assert paused_2["__interrupt__"][0].value["revision_count"] == 2
    assert "Add 90-day KPI targets." in fake.seen_human_notes[-1]
    assert fake.calls == ["researcher", "analyst", "critic", "analyst", "critic"]

    # Even though Critic suggested 'revise' (score 7), Human overrides and approves
    final = graph.invoke(Command(resume={"decision": "approve", "notes": "Good enough for client."}), config)
    assert "__interrupt__" not in final
    assert fake.calls == ["researcher", "analyst", "critic", "analyst", "critic", "report"]
    assert final["human_decision"] == "approve"
    assert final["final_report"] == "# Final Human-Approved Report"
