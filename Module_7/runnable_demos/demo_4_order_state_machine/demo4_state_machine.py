from order_graph import graph, new_order

ORDERS = [
    new_order("SE-1001", days=10, opened=False, electronics=False),  # eligible
    new_order("SE-2002", days=35, opened=True, electronics=True),    # rejected by policy
    new_order("SE-3003", days=20, opened=True, electronics=False),   # eligible (may retry)
    new_order("BAD-9",   days=5,  opened=False, electronics=False),  # invalid order id
]


def main():
    for order in ORDERS:
        final = graph.invoke(order)
        print(f"{order['order_id']:8s} -> {final['status']:9s} "
              f"(attempts={final['attempts']}, error={final['error']})")


if __name__ == "__main__":
    main()
