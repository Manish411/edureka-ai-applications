from langchain.agents import create_agent

from shopease_llm import get_llm


def check_order_status(order_id: str) -> str:
    """Look up an order's current status."""
    return f"Order {order_id}: shipped, arriving Friday."


agent = create_agent(
    get_llm(),
    tools=[check_order_status],
    system_prompt="You are a ShopEase support agent. Use tools when they help.",
)

if __name__ == "__main__":
    result = agent.invoke({"messages": [("user", "Where is order SE-4471?")]})
    print(result["messages"][-1].content)
