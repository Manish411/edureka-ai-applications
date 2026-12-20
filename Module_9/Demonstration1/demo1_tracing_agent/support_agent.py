import random
import time

from langchain.agents import create_agent
from langchain_core.tools import tool
from langsmith import traceable

from shopease_llm import get_llm

_ORDERS = {
    "SE-4471": {"status": "shipped", "eta": "Friday", "days_since_delivery": None,
                "item": "Wireless headphones", "final_sale": False},
    "SE-1001": {"status": "delivered", "eta": None, "days_since_delivery": 12,
                "item": "Cotton bedsheet set", "final_sale": False},
    "SE-2002": {"status": "delivered", "eta": None, "days_since_delivery": 35,
                "item": "Blender (electronics)", "final_sale": False},
    "SE-3003": {"status": "delivered", "eta": None, "days_since_delivery": 60,
                "item": "Clearance running shoes", "final_sale": True},
}

RETURN_POLICY = """ShopEase Return & Refund Policy
1) Full refund within 30 days of the delivery date.
2) Day 31-45: store credit only, and only if unopened / unused in original packaging.
3) After day 45: no return or refund, EXCEPT items that arrived damaged or defective
   (reportable any time within 90 days).
4) Opened electronics: returnable only within 30 days AND only if defective.
   Opened electronics past day 30 are not eligible for refund or credit.
5) Final sale / clearance items are never eligible for return or refund."""


@traceable(name="lookup_order_db", run_type="retriever")
def _lookup_order_db(order_id: str) -> dict:
    """Simulated order-database read, with realistic latency."""
    time.sleep(random.uniform(0.05, 0.2))
    return _ORDERS.get(order_id.upper().strip(), {})


@traceable(name="load_return_policy", run_type="retriever")
def _load_return_policy() -> str:
    """Simulated policy-document fetch."""
    time.sleep(0.05)
    return RETURN_POLICY


@tool
def lookup_order(order_id: str) -> str:
    """Look up a ShopEase order by its ID (e.g. SE-4471).

    Returns the order status, item, delivery ETA and how many days have passed
    since delivery. Returns 'not found' for unknown IDs.
    """
    record = _lookup_order_db(order_id)
    if not record:
        return f"Order {order_id} not found in the ShopEase system."
    return (
        f"Order {order_id.upper()}: item={record['item']}, status={record['status']}, "
        f"eta={record['eta']}, days_since_delivery={record['days_since_delivery']}, "
        f"final_sale={record['final_sale']}"
    )


@tool
def get_return_policy() -> str:
    """Return the full text of the ShopEase return and refund policy.

    Call this before giving any customer a refund or return verdict.
    """
    return _load_return_policy()


@tool
def get_shipping_estimate(destination_pincode: str) -> str:
    """Estimate remaining shipping time to an Indian PIN code."""
    time.sleep(0.05)
    days = 2 if destination_pincode.startswith(("56", "40", "11")) else 4
    return f"Estimated delivery to {destination_pincode}: {days} business days."


SYSTEM_PROMPT = (
    "You are a ShopEase customer-support agent. "
    "Use lookup_order to fetch real order facts before answering — never guess an order's status. "
    "Use get_return_policy before issuing any refund or return verdict, and name the rule number "
    "you applied. Be concise: three sentences or fewer. "
    "If the customer is not eligible, say so plainly and explain why."
)

TOOLS = [lookup_order, get_return_policy, get_shipping_estimate]


def build_agent():
    """Compile the ShopEase support agent (a LangGraph under the hood)."""
    return create_agent(get_llm(), tools=TOOLS, system_prompt=SYSTEM_PROMPT)


# A module-level instance so `langgraph dev` or other tooling can import it.
def get_agent():
    global _AGENT
    try:
        return _AGENT
    except NameError:
        _AGENT = build_agent()
        return _AGENT
