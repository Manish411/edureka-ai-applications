"""Offline tests verifying LCEL composition with fake Runnable LLMs."""

from langchain_core.runnables import RunnableLambda

from src.chains.multi_llm_pipeline import build_pipeline
from src.components.llms import ModelBundle
from src.components.transforms import compute_draft_metrics, prepare_synthesis_inputs


def test_compute_draft_metrics():
    state = {
        "outline": "one two three",
        "branches": {
            "deep_dive": "four five six seven",
            "analogy_and_pitfalls": "eight nine",
        },
    }
    metrics = compute_draft_metrics(state)
    assert metrics["outline_words"] == 3
    assert metrics["deep_dive_words"] == 4
    assert metrics["analogy_words"] == 2
    assert metrics["total_draft_words"] == 9
    assert metrics["estimated_read_minutes"] == 1


def test_prepare_synthesis_inputs_flattens_nested_fields():
    state = {
        "topic": "LCEL",
        "audience": "engineers",
        "outline": "- a\n- b",
        "branches": {"deep_dive": "detail", "analogy_and_pitfalls": "analogy"},
        "metrics": {"summary": "10 draft words"},
    }
    flat = prepare_synthesis_inputs(state)
    assert flat["topic"] == "LCEL"
    assert flat["deep_dive"] == "detail"
    assert flat["analogy_and_pitfalls"] == "analogy"
    assert flat["metrics_summary"] == "10 draft words"


def test_full_lcel_pipeline_with_mock_llms():
    seen_calls = []

    def make_fake_llm(tag: str):
        def _respond(prompt_value):
            text = prompt_value.to_string() if hasattr(prompt_value, "to_string") else str(prompt_value)
            seen_calls.append((tag, text))
            return f"[{tag}] output"

        return RunnableLambda(_respond)

    bundle = ModelBundle(
        fast_llm=make_fake_llm("FAST"),
        writer_llm=make_fake_llm("WRITER"),
        reviewer_llm=make_fake_llm("REVIEWER"),
        model_names={
            "fast_llm": "mock-fast",
            "writer_llm": "mock-writer",
            "reviewer_llm": "mock-reviewer",
        },
    )
    pipeline = build_pipeline(bundle)
    result = pipeline.invoke({"topic": "LCEL Chains", "audience": "devs"})

    assert result["outline"] == "[FAST] output"
    assert result["branches"]["deep_dive"] == "[WRITER] output"
    assert result["branches"]["analogy_and_pitfalls"] == "[REVIEWER] output"
    assert result["final_brief"] == "[REVIEWER] output"
    assert result["metrics"]["total_draft_words"] == 6
    assert [tag for tag, _ in seen_calls] == ["FAST", "WRITER", "REVIEWER", "REVIEWER"]
