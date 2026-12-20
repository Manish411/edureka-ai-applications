import random
import time

from langchain.agents import create_agent
from langchain_core.messages import HumanMessage, SystemMessage
from langchain_core.tools import tool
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

ANSWER_CONTRACT = (
    "State exactly one outcome — full refund, store credit only, or not eligible — "
    "in your first sentence. Name the rule you applied as \"rule N\". "
    "Stay under 60 words. If the question is not about returns, say so and do not "
    "invent a refund outcome."
)

_ORDERS = {
    "SE-1001": {"item": "Cotton bedsheet set", "days_since_delivery": 12,
                "opened": True, "electronics": False, "final_sale": False, "defective": False},
    "SE-2002": {"item": "Blender", "days_since_delivery": 35,
                "opened": True, "electronics": True, "final_sale": False, "defective": False},
    "SE-3003": {"item": "Clearance running shoes", "days_since_delivery": 60,
                "opened": True, "electronics": False, "final_sale": True, "defective": False},
    "SE-4471": {"item": "Wireless headphones", "days_since_delivery": 38,
                "opened": False, "electronics": True, "final_sale": False, "defective": False},
    "SE-5005": {"item": "Ceramic vase", "days_since_delivery": 70,
                "opened": True, "electronics": False, "final_sale": False, "defective": True},
}


# --------------------------------------------------------------------------
# Arm A — single-shot prompt
# --------------------------------------------------------------------------

SINGLE_SHOT_PROMPT = f"""You are a ShopEase Returns & Refunds specialist.

{RETURN_POLICY}

Order records you may refer to:
{chr(10).join(f"  {oid}: {rec}" for oid, rec in _ORDERS.items())}

{ANSWER_CONTRACT}
"""


def make_single_shot():
    llm = get_llm(temperature=0.0, max_tokens=300)

    @traceable(name="strategy_single_shot")
    def target(inputs: dict) -> dict:
        started = time.perf_counter()
        reply = llm.invoke(
            [SystemMessage(content=SINGLE_SHOT_PROMPT),
             HumanMessage(content=inputs["question"])]
        ).content.strip()
        return {"answer": reply, "strategy": "single_shot",
                "latency_s": round(time.perf_counter() - started, 3),
                "model_calls": 1}

    return target


# --------------------------------------------------------------------------
# Arm B — tool-using agent
# --------------------------------------------------------------------------

@tool
def lookup_order(order_id: str) -> str:
    """Look up a ShopEase order: item, days since delivery, opened/electronics/
    final-sale flags and whether it was reported defective."""
    time.sleep(random.uniform(0.02, 0.08))
    record = _ORDERS.get(order_id.upper().strip())
    return str(record) if record else f"Order {order_id} not found."


@tool
def get_return_policy() -> str:
    """Return the full ShopEase return and refund policy text."""
    return RETURN_POLICY


TOOL_AGENT_PROMPT = (
    "You are a ShopEase Returns & Refunds specialist. "
    "Call get_return_policy before every verdict. If the customer names an order ID, "
    "call lookup_order for the real facts instead of assuming them. " + ANSWER_CONTRACT
)


def make_tool_agent():
    agent = create_agent(
        get_llm(temperature=0.0, max_tokens=400),
        tools=[lookup_order, get_return_policy],
        system_prompt=TOOL_AGENT_PROMPT,
    )

    @traceable(name="strategy_tool_agent")
    def target(inputs: dict) -> dict:
        started = time.perf_counter()
        result = agent.invoke({"messages": [("user", inputs["question"])]})
        messages = result["messages"]
        calls = sum(len(getattr(m, "tool_calls", None) or []) for m in messages)
        return {"answer": messages[-1].content.strip(), "strategy": "tool_agent",
                "latency_s": round(time.perf_counter() - started, 3),
                "model_calls": 1 + calls}

    return target


STRATEGIES = {
    "single_shot": make_single_shot,
    "tool_agent": make_tool_agent,
}
