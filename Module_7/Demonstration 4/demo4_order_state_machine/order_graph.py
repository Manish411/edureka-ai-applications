import random
from typing import Optional, TypedDict

from langgraph.graph import END, START, StateGraph

MAX_ATTEMPTS = 3


class OrderState(TypedDict):
    order_id: str
    days_since_delivery: int
    opened: bool
    is_electronics: bool
    status: str            # processing | eligible | refunded | rejected | escalated | failed
    attempts: int
    error: Optional[str]


def validate_order(state: OrderState) -> dict:
    """Reject unknown order ids before doing any work."""
    if not state["order_id"].startswith("SE-"):
        return {"status": "rejected", "error": "unknown order id"}
    return {"status": "processing"}


def check_policy(state: OrderState) -> dict:
    """Apply the ShopEase return policy gate."""
    d, opened, elec = state["days_since_delivery"], state["opened"], state["is_electronics"]
    if elec and opened and d > 30:
        return {"status": "rejected", "error": "opened electronics past 30 days"}
    if d <= 30 or (d <= 45 and not opened):
        return {"status": "eligible"}
    return {"status": "rejected", "error": "outside return window"}


def process_refund(state: OrderState) -> dict:
    """Call the (mock) payment gateway, which fails ~50% of the time."""
    attempts = state["attempts"] + 1
    if random.random() < 0.5:
        return {"attempts": attempts, "status": "failed", "error": "gateway timeout"}
    return {"attempts": attempts, "status": "refunded", "error": None}


def escalate(state: OrderState) -> dict:
    """Terminal state: hand the case to a human agent."""
    return {"status": "escalated"}


def after_validate(state: OrderState) -> str:
    return "check_policy" if state["status"] == "processing" else END


def after_policy(state: OrderState) -> str:
    return "process_refund" if state["status"] == "eligible" else END


def after_refund(state: OrderState) -> str:
    if state["status"] == "refunded":
        return END
    if state["attempts"] >= MAX_ATTEMPTS:
        return "escalate"          # give up automated retries -> human
    return "process_refund"        # bounded retry loop


def build_graph():
    builder = StateGraph(OrderState)
    builder.add_node("validate_order", validate_order)
    builder.add_node("check_policy", check_policy)
    builder.add_node("process_refund", process_refund)
    builder.add_node("escalate", escalate)

    builder.add_edge(START, "validate_order")
    builder.add_conditional_edges("validate_order", after_validate,
                                  {"check_policy": "check_policy", END: END})
    builder.add_conditional_edges("check_policy", after_policy,
                                  {"process_refund": "process_refund", END: END})
    builder.add_conditional_edges("process_refund", after_refund,
                                  {"process_refund": "process_refund",
                                   "escalate": "escalate", END: END})
    builder.add_edge("escalate", END)
    return builder.compile()


graph = build_graph()


def new_order(order_id, days, opened, electronics) -> OrderState:
    return {"order_id": order_id, "days_since_delivery": days, "opened": opened,
            "is_electronics": electronics, "status": "", "attempts": 0, "error": None}
