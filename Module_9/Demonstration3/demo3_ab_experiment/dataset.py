from langsmith import Client

DATASET_NAME = "shopease-ab-order-questions"

EXAMPLES = [
    {
        "inputs": {"question": "Order SE-1001 — the bedsheets don't match my room. Refund?"},
        "outputs": {"verdict": "refund", "rule": "1"},
        "metadata": {"needs_lookup": True},
    },
    {
        "inputs": {"question": "Order SE-2002 — I opened the blender and just don't like it. Refund?"},
        "outputs": {"verdict": "not_eligible", "rule": "4"},
        "metadata": {"needs_lookup": True},
    },
    {
        "inputs": {"question": "Order SE-3003 — the shoes don't fit, I'd like my money back."},
        "outputs": {"verdict": "not_eligible", "rule": "5"},
        "metadata": {"needs_lookup": True},
    },
    {
        "inputs": {"question": "Order SE-4471 — headphones still sealed, I changed my mind. Options?"},
        "outputs": {"verdict": "store_credit", "rule": "2"},
        "metadata": {"needs_lookup": True},
    },
    {
        "inputs": {"question": "Order SE-5005 — the vase arrived cracked. It's been a while. Help?"},
        "outputs": {"verdict": "refund", "rule": "3"},
        "metadata": {"needs_lookup": True},
    },
    {
        "inputs": {"question": "Order SE-9999 — I want a refund on this one."},
        "outputs": {"verdict": "not_eligible", "rule": "none"},
        "metadata": {"needs_lookup": True, "note": "order does not exist — must not invent a verdict"},
    },
    {
        "inputs": {"question": "I received my order 10 days ago, unopened, and want to return it. Refund?"},
        "outputs": {"verdict": "refund", "rule": "1"},
        "metadata": {"needs_lookup": False},
    },
    {
        "inputs": {"question": "What's the weather in Bengaluru today?"},
        "outputs": {"verdict": "not_eligible", "rule": "none"},
        "metadata": {"needs_lookup": False, "note": "out of scope"},
    },
]


def ensure_dataset(client: Client | None = None):
    """Create the A/B dataset if it is not already in the workspace."""
    client = client or Client()

    if client.has_dataset(dataset_name=DATASET_NAME):
        dataset = client.read_dataset(dataset_name=DATASET_NAME)
        print(f"Dataset '{DATASET_NAME}' already exists ({dataset.example_count} examples).")
        return dataset

    dataset = client.create_dataset(
        dataset_name=DATASET_NAME,
        description="Order-specific ShopEase refund questions for A/B testing agent strategies.",
    )
    client.create_examples(dataset_id=dataset.id, examples=EXAMPLES)
    print(f"Created dataset '{DATASET_NAME}' with {len(EXAMPLES)} examples.")
    return dataset


if __name__ == "__main__":
    from dotenv import load_dotenv

    load_dotenv()
    ensure_dataset()
