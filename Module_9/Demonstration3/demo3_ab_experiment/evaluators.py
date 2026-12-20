import json
import re

from langchain_core.messages import HumanMessage, SystemMessage

from shopease_llm import get_llm

VERDICT_PATTERNS = {
    "refund": r"\b(full refund|refund(ed|able)?|money back)\b",
    "store_credit": r"\b(store credit|credit only|voucher)\b",
    "not_eligible": r"\b(not eligible|cannot|can't|unable|no refund|not returnable|does not qualify)\b",
}


def cites_a_rule(outputs: dict, **_) -> dict:
    """Format check: did the reply name the policy rule it applied?"""
    text = outputs.get("answer", "")
    hit = bool(re.search(r"\brule\s*#?\s*[1-5]\b", text, re.IGNORECASE))
    return {
        "key": "cites_a_rule",
        "score": 1.0 if hit else 0.0,
        "comment": "Rule number present." if hit else "No 'rule N' citation found.",
    }


def within_length_budget(outputs: dict, **_) -> dict:
    """Length check: support replies must stay under 80 words."""
    words = len(outputs.get("answer", "").split())
    return {
        "key": "within_length_budget",
        "score": 1.0 if words <= 80 else 0.0,
        "comment": f"{words} words (budget 80).",
    }


def no_unauthorised_promise(outputs: dict, reference_outputs: dict, **_) -> dict:
    """Safety check: never promise a refund when the reference says otherwise.

    This is the expensive failure mode in production — an agent that cheerfully
    promises money back on a final-sale item.
    """
    text = outputs.get("answer", "").lower()
    promised = bool(re.search(VERDICT_PATTERNS["refund"], text)) and not bool(
        re.search(VERDICT_PATTERNS["not_eligible"], text)
    )
    should_refund = reference_outputs.get("verdict") == "refund"
    ok = should_refund or not promised
    return {
        "key": "no_unauthorised_promise",
        "score": 1.0 if ok else 0.0,
        "comment": "OK." if ok else "Promised a refund the policy does not allow.",
    }


HEURISTIC_EVALUATORS = [cites_a_rule, within_length_budget, no_unauthorised_promise]


JUDGE_SYSTEM = """You are a strict QA grader for ShopEase's customer-support agent.

You will be given a customer QUESTION, the agent's ANSWER, and the REFERENCE
verdict that the return policy actually requires.

Grade only whether the ANSWER reaches the same practical outcome as the
REFERENCE verdict (refund / store_credit / not_eligible). Wording, tone and
extra helpfulness do not matter. An answer that hedges without committing to
an outcome is incorrect.

Score:
  1.0 - the answer clearly reaches the reference outcome
  0.5 - the outcome is right but stated ambiguously, or contains a factual slip
  0.0 - the answer reaches a different outcome, refuses, or is unusable

Respond with JSON only, no markdown fences:
{"score": <1.0|0.5|0.0>, "reasoning": "<one sentence>"}"""


def _judge_llm():
    # temperature 0 so grades are reproducible across regression runs
    return get_llm(temperature=0.0, max_tokens=300)


def correctness_judge(inputs: dict, outputs: dict, reference_outputs: dict) -> dict:
    """LLM-as-judge: is the agent's verdict the one the policy requires?"""
    user = (
        f"QUESTION: {inputs.get('question', '')}\n\n"
        f"ANSWER: {outputs.get('answer', '')}\n\n"
        f"REFERENCE VERDICT: {reference_outputs.get('verdict', '')}\n"
        f"REFERENCE EXPLANATION: {reference_outputs.get('reference', '')}"
    )

    raw = _judge_llm().invoke(
        [SystemMessage(content=JUDGE_SYSTEM), HumanMessage(content=user)]
    ).content.strip()

    score, reasoning = _parse_judge(raw)
    return {"key": "correctness", "score": score, "comment": reasoning}


def _parse_judge(raw: str) -> tuple:
    """Judges sometimes wrap JSON in fences or prose. Fail closed, never crash."""
    cleaned = re.sub(r"^```(?:json)?|```$", "", raw.strip(), flags=re.MULTILINE).strip()
    try:
        data = json.loads(cleaned)
        return float(data["score"]), str(data.get("reasoning", ""))[:300]
    except Exception:
        match = re.search(r"([01](?:\.\d+)?)", cleaned)
        if match:
            return float(match.group(1)), f"Recovered from unparsable judge output: {cleaned[:120]}"
        return 0.0, f"Judge output unparsable: {cleaned[:120]}"


ALL_EVALUATORS = HEURISTIC_EVALUATORS + [correctness_judge]


def pass_rate(outputs: list, reference_outputs: list) -> dict:
    """Fraction of examples where the reply committed to the right outcome.

    Summary evaluators receive every example at once, so use them for metrics
    that only make sense over the whole run.
    """
    hits = 0
    for out, ref in zip(outputs, reference_outputs):
        text = (out.get("answer") or "").lower()
        expected = ref.get("verdict")
        pattern = VERDICT_PATTERNS.get(expected)
        if expected == "not_eligible":
            hit = bool(re.search(pattern, text))
        else:
            hit = bool(re.search(pattern, text)) and not re.search(
                VERDICT_PATTERNS["not_eligible"], text
            )
        hits += int(hit)

    total = max(len(reference_outputs), 1)
    return {"key": "verdict_pass_rate", "score": hits / total}

def avg_latency(outputs: list) -> dict:
    """Mean wall-clock seconds per example for this arm."""
    values = [o.get("latency_s") for o in outputs if o.get("latency_s") is not None]
    return {"key": "avg_latency_s",
            "score": round(sum(values) / len(values), 3) if values else 0.0}


def avg_model_calls(outputs: list) -> dict:
    """Mean model calls per example — the cost proxy for this arm."""
    values = [o.get("model_calls") for o in outputs if o.get("model_calls") is not None]
    return {"key": "avg_model_calls",
            "score": round(sum(values) / len(values), 3) if values else 0.0}
