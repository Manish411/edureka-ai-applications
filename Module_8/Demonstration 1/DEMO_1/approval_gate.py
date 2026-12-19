import warnings
warnings.filterwarnings("ignore")

from dotenv import load_dotenv
load_dotenv()

import uuid
from typing_extensions import TypedDict
from langgraph.graph import StateGraph, START, END
from langgraph.checkpoint.memory import InMemorySaver
from langgraph.types import interrupt, Command


class ActionState(TypedDict):
    action: str
    decision: str
    result: str


def propose_action(state: ActionState) -> dict:
    print(f"Agent wants to perform: {state['action']}")
    return {}


def human_approval(state: ActionState) -> dict:
  
    decision = interrupt({
        "question": "Approve this action?",
        "action": state["action"],
    })
    return {"decision": decision}


def execute_action(state: ActionState) -> dict:
    return {"result": f"Executed: {state['action']}"}


def cancel_action(state: ActionState) -> dict:
    return {"result": f"Cancelled: {state['action']}"}


def route_decision(state: ActionState) -> str:
    return "execute" if state["decision"] == "approve" else "cancel"


builder = StateGraph(ActionState)
builder.add_node("propose_action", propose_action)
builder.add_node("human_approval", human_approval)
builder.add_node("execute_action", execute_action)
builder.add_node("cancel_action", cancel_action)

builder.add_edge(START, "propose_action")
builder.add_edge("propose_action", "human_approval")
builder.add_conditional_edges(
    "human_approval",
    route_decision,
    {"execute": "execute_action", "cancel": "cancel_action"},
)
builder.add_edge("execute_action", END)
builder.add_edge("cancel_action", END)

graph = builder.compile(checkpointer=InMemorySaver())


def run():
    print("Human Approval Gate Demo (type 'quit' to exit)")
    print("Describe ANY action — it will pause for your approval before 'executing'.\n")

    while True:
        action = input("Action that needs approval: ").strip()

        if action.lower() in ("quit", "exit"):
            print("Goodbye!")
            break

        if not action:
            continue

        thread_id = str(uuid.uuid4())
        config = {"configurable": {"thread_id": thread_id}}

        result = graph.invoke(
            {"action": action, "decision": "", "result": ""},
            config,
        )

        if "__interrupt__" in result:
            payload = result["__interrupt__"][0].value
            print("\n" + "=" * 60)
            print("HUMAN APPROVAL NEEDED")
            print("=" * 60)
            print(f"Proposed action: {payload['action']}")
            print("=" * 60)

            answer = input("Type 'approve' or 'reject': ").strip().lower()
            result = graph.invoke(Command(resume=answer), config)

        print("\n" + "=" * 60)
        print("FINAL RESULT")
        print("=" * 60)
        print(result["result"])
        print("=" * 60 + "\n")


if __name__ == "__main__":
    run()