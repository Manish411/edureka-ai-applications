"""Offline unit tests verifying the Critic -> Analyst feedback loop and max_revisions bound."""

from types import SimpleNamespace

from consulting_graph import CriticReview, build_graph, initial_state


class _FakeModel:
    """Deterministic stub supporting .invoke() and .with_structured_output()."""

    def __init__(self, critic_decisions: list[CriticReview]):
        self._critic_decisions = list(critic_decisions)
        self.calls: list[str] = []

    def invoke(self, messages):
        sys_text = messages[0].content
        if "Researcher Agent" in sys_text:
            self.calls.append("researcher")
            return SimpleNamespace(content="Evidence: heavy foundry concentration in Taiwan; long substrate lead times.")
        if "Analyst Agent" in sys_text:
            self.calls.append("analyst")
            if "Critic Agent feedback" in messages[1].content:
                return SimpleNamespace(content="Revised analysis with quantified risk matrix, China+1, KPIs, and trade-offs.")
            return SimpleNamespace(content="Initial brief analysis lacking quantified KPIs.")
        if "Report Agent" in sys_text:
            self.calls.append("report")
            return SimpleNamespace(content="# Executive Consulting Report\nApproved strategy.")
        raise AssertionError(f"Unexpected prompt: {sys_text}")

    def with_structured_output(self, schema):
        assert schema is CriticReview
        parent = self

        class _Reviewer:
            def invoke(self_inner, messages):
                parent.calls.append("critic")
                return parent._critic_decisions.pop(0)

        return _Reviewer()


def test_critic_sends_work_back_to_analyst_then_approves():
    fake = _FakeModel(
        [
            CriticReview(status="revise", score=5, feedback="Add quantified risk matrix, KPIs, and 90-day roadmap."),
            CriticReview(status="approve", score=9, feedback="All 5 consulting standards satisfied."),
        ]
    )
    graph = build_graph(llm=fake)
    final = graph.invoke(initial_state(max_revisions=2))

    assert fake.calls == ["researcher", "analyst", "critic", "analyst", "critic", "report"]
    assert final["revision_count"] == 2
    assert final["critique_status"] == "approve"
    assert final["critique_score"] == 9
    assert "Executive Consulting Report" in final["final_report"]


def test_max_revisions_caps_feedback_loop():
    fake = _FakeModel(
        [
            CriticReview(status="revise", score=4, feedback="Needs more detail."),
            CriticReview(status="revise", score=6, feedback="Still missing cost trade-offs."),
        ]
    )
    graph = build_graph(llm=fake)
    final = graph.invoke(initial_state(max_revisions=1))

    assert fake.calls == ["researcher", "analyst", "critic", "analyst", "critic", "report"]
    assert final["revision_count"] == 2
    assert final["final_report"].startswith("# Executive Consulting Report")
