from langchain_core.messages import HumanMessage, SystemMessage
from langsmith import traceable

from shopease_llm import get_llm

RETURN_POLICY = """ShopEase Return & Refund Policy
1) Full refund within 30 days of the delivery date.
2) Day 31-45: store credit only, and only if unopened / unused in original packaging.
3) After day 45: no return or refund, EXCEPT items that arrived damaged or defective
   (reportable any time within 90 days).
4) Opened electronics: returnable only within 30 days AND only if defective.
   Opened electronics past day 30 are not eligible for refund or credit.
5) Final sale / clearance items are never eligible for return or refund."""


# --- v1: the naive prompt. Correct policy, no instructions about how to answer.
PROMPT_V1 = f"""You are a ShopEase support agent. Answer the customer's return question.

{RETURN_POLICY}
"""

# --- v2: the hardened prompt. Same policy, explicit output contract.
PROMPT_V2 = f"""You are a ShopEase Returns & Refunds specialist.

{RETURN_POLICY}

How to answer, every time:
1. Decide exactly one outcome: full refund, store credit only, or not eligible.
2. State that outcome in your first sentence, in plain words. Never hedge.
3. Name the rule you applied, written as "rule N".
4. Stay under 60 words.
5. If the question is not about returns or refunds, say you can't answer it from
   the return policy and do NOT invent a refund outcome or product details.
"""

PROMPTS = {"v1-naive": PROMPT_V1, "v2-hardened": PROMPT_V2}


def make_target(prompt_version: str):
    """Build the target callable that LangSmith's evaluate() will run.

    A target takes the example's `inputs` dict and returns a dict — the keys
    of that dict are what your evaluators receive as `outputs`.
    """
    system_prompt = PROMPTS[prompt_version]
    llm = get_llm(temperature=0.0, max_tokens=400)

    @traceable(name=f"shopease_policy_agent[{prompt_version}]")
    def target(inputs: dict) -> dict:
        reply = llm.invoke(
            [SystemMessage(content=system_prompt),
             HumanMessage(content=inputs["question"])]
        ).content.strip()
        return {"answer": reply, "prompt_version": prompt_version}

    return target
