from graph import build_graph, seed_customer_facts


def run_turn(app, config, text):
    print(f"\n> {text}")
    result = app.invoke({"messages": [("user", text)]}, config)
    reply = result["messages"][-1].content
    print(f"assistant: {reply}")
    return reply


def main():
    app, store = build_graph()

    # Seed a durable, user-level fact set once -- independent of any
    # particular thread_id.
    seed_customer_facts(
        store,
        user_id="cust_482",
        facts="Preferred name: Priya. VIP tier: Gold. Last order: SE-10293.",
    )

    print("=" * 70)
    print("THREAD conv-1 (user cust_482) -- within-conversation memory")
    print("=" * 70)
    cfg_a = {"configurable": {"thread_id": "conv-1", "user_id": "cust_482"}}
    run_turn(app, cfg_a, "Hi, I ordered a blender last week.")
    run_turn(app, cfg_a, "Is it eligible for a refund if I'm not happy with it?")
    run_turn(app, cfg_a, "What did I just tell you I ordered?")

    print("\n" + "=" * 70)
    print("THREAD conv-2 (same user cust_482, brand-new thread) -- user-level memory")
    print("=" * 70)
    cfg_b = {"configurable": {"thread_id": "conv-2", "user_id": "cust_482"}}
    run_turn(app, cfg_b, "Hi again!")
    run_turn(app, cfg_b, "What did we talk about earlier?")

    print("\n" + "=" * 70)
    print("THREAD conv-3 (unknown user cust_999) -- no memory leakage")
    print("=" * 70)
    cfg_c = {"configurable": {"thread_id": "conv-3", "user_id": "cust_999"}}
    run_turn(app, cfg_c, "Hi, do you know who I am?")


if __name__ == "__main__":
    main()
