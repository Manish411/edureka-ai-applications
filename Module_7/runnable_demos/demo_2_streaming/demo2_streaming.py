from langchain_core.messages import HumanMessage

from chat_graph import graph


def stream_updates(message: str):
    print("── node-by-node (stream_mode='updates') " + "─" * 28)
    inputs = {"messages": [HumanMessage(content=message)], "category": ""}
    for chunk in graph.stream(inputs, stream_mode="updates"):
        for node_name, delta in chunk.items():
            print(f"[{node_name} finished] {delta}")


def stream_tokens(message: str):
    print("\n── reply tokens (stream_mode='messages') " + "─" * 27)
    inputs = {"messages": [HumanMessage(content=message)], "category": ""}
    for token, meta in graph.stream(inputs, stream_mode="messages"):
        if meta.get("langgraph_node") == "respond" and token.content:
            print(token.content, end="", flush=True)
    print()


if __name__ == "__main__":
    msg = "My blender stopped working; I opened it 35 days ago. Can I get a refund?"
    print(f"CUSTOMER: {msg}\n")
    stream_updates(msg)
    stream_tokens(msg)
