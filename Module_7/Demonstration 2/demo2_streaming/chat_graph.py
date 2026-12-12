from typing import Annotated, TypedDict

from langchain_core.messages import AIMessage, HumanMessage, SystemMessage
from langgraph.graph import END, START, StateGraph
from langgraph.graph.message import add_messages

from shopease_llm import get_llm

llm = get_llm()

CATEGORIES = ["order_status", "refund_policy", "shipping", "product_defect", "other"]


class ChatState(TypedDict):
    messages: Annotated[list, add_messages]   # reducer appends, never overwrites
    category: str


def _last_user_text(state: ChatState) -> str:
    for msg in reversed(state["messages"]):
        if isinstance(msg, HumanMessage):
            return msg.content
    return state["messages"][-1].content


def classify(state: ChatState) -> dict:
    """Label the message and drop a routing note into the conversation."""
    sys = SystemMessage(content=(
        "Classify the ShopEase customer message as one of: " + ", ".join(CATEGORIES) +
        ". Reply with the label only."
    ))
    label = llm.invoke([sys, HumanMessage(content=_last_user_text(state))]).content.strip().lower()
    if label not in CATEGORIES:
        label = "other"
    return {"category": label, "messages": [AIMessage(content=f"(routing to: {label})")]}


def respond(state: ChatState) -> dict:
    """Draft the specialist reply for the chosen category."""
    sys = SystemMessage(content=(
        f"You are ShopEase's {state['category']} specialist. Answer the customer helpfully."
    ))
    reply = llm.invoke([sys, HumanMessage(content=_last_user_text(state))])
    return {"messages": [reply]}


def build_graph():
    builder = StateGraph(ChatState)
    builder.add_node("classify", classify)
    builder.add_node("respond", respond)
    builder.add_edge(START, "classify")
    builder.add_edge("classify", "respond")
    builder.add_edge("respond", END)
    return builder.compile()


graph = build_graph()
