from typing import TypedDict

from langchain_core.messages import HumanMessage, SystemMessage
from langgraph.graph import END, START, StateGraph

from shopease_llm import get_llm

llm = get_llm()

CATEGORIES = ["order_status", "refund_policy", "shipping", "product_defect", "other"]


class TriageState(TypedDict):
    message: str      # incoming customer message
    category: str     # label chosen by the classifier node
    reply: str        # draft reply written by a specialist node


def classify(state: TriageState) -> dict:
    """Classify the incoming message into exactly one support category."""
    sys = SystemMessage(content=(
        "You are a support-triage classifier for ShopEase. Read the customer "
        "message and reply with EXACTLY ONE label from: " + ", ".join(CATEGORIES) +
        ". Reply with the label only -- no punctuation, no explanation."
    ))
    out = llm.invoke([sys, HumanMessage(content=state["message"])])
    label = out.content.strip().lower()
    return {"category": label if label in CATEGORIES else "other"}


REFUND_PERSONA = (
    "You are ShopEase's Refund & Returns specialist. Apply this policy exactly:\n"
    "1) Full refund within 30 days of delivery.\n"
    "2) Day 31-45: store credit only, and only if the item is unopened.\n"
    "3) After day 45: no refund unless damaged/defective (report within 90 days).\n"
    "4) Opened electronics: returnable only within 30 days AND only if defective. "
    "Opened electronics past day 30 are never eligible.\n"
    "5) Final-sale / clearance items are never returnable.\n"
    "Give the customer a clear verdict and name the rule you applied."
)
ORDER_PERSONA = (
    "You are ShopEase's order-status specialist. Help the customer locate their "
    "order. Be concise and friendly; if you need an order ID, ask for it."
)
SHIPPING_PERSONA = (
    "You are ShopEase's shipping specialist. Address delivery delays, tracking, "
    "and carrier issues. Be empathetic and concrete."
)
DEFECT_PERSONA = (
    "You are ShopEase's product-defect specialist. Handle damaged or defective "
    "items and apply the 90-day damaged/defective reporting window."
)
GENERAL_PERSONA = (
    "You are a friendly ShopEase support agent. Help with anything that does not "
    "fit a specific category."
)

PERSONAS = {
    "order_status": ORDER_PERSONA,
    "refund_policy": REFUND_PERSONA,
    "shipping": SHIPPING_PERSONA,
    "product_defect": DEFECT_PERSONA,
    "other": GENERAL_PERSONA,
}


def make_specialist(persona: str):
    """Return a reusable specialist node bound to a system persona."""
    def specialist(state: TriageState) -> dict:
        out = llm.invoke([SystemMessage(content=persona),
                          HumanMessage(content=state["message"])])
        return {"reply": out.content.strip()}
    return specialist


def route(state: TriageState) -> str:
    """Router: the returned key maps to a node in add_conditional_edges."""
    return state["category"]


def build_graph():
    builder = StateGraph(TriageState)
    builder.add_node("classify", classify)
    for cat in CATEGORIES:
        builder.add_node(cat, make_specialist(PERSONAS[cat]))

    builder.add_edge(START, "classify")
    builder.add_conditional_edges("classify", route, {c: c for c in CATEGORIES})
    for cat in CATEGORIES:
        builder.add_edge(cat, END)
    return builder.compile()


graph = build_graph()
