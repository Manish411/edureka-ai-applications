from langsmith import Client

DATASET_NAME = "shopease-refund-policy-qa"

RETURN_POLICY = """ShopEase Return & Refund Policy
1) Full refund within 30 days of the delivery date.
2) Day 31-45: store credit only, and only if unopened / unused in original packaging.
3) After day 45: no return or refund, EXCEPT items that arrived damaged or defective
   (reportable any time within 90 days).
4) Opened electronics: returnable only within 30 days AND only if defective.
   Opened electronics past day 30 are not eligible for refund or credit.
5) Final sale / clearance items are never eligible for return or refund."""


# verdict is one of: refund | store_credit | not_eligible
EXAMPLES = [
    # ---------------------------- golden ----------------------------------
    {
        "inputs": {"question": "I got my bedsheets 12 days ago and they don't match my room. Can I get a refund?"},
        "outputs": {"verdict": "refund", "rule": "1",
                    "reference": "Yes — within the 30-day window, so a full refund applies (rule 1)."},
        "metadata": {"difficulty": "golden", "topic": "standard_return"},
    },
    {
        "inputs": {"question": "My order arrived 38 days ago. The box is unopened. What are my options?"},
        "outputs": {"verdict": "store_credit", "rule": "2",
                    "reference": "Day 31-45 and unopened, so store credit only, not a cash refund (rule 2)."},
        "metadata": {"difficulty": "golden", "topic": "store_credit"},
    },
    {
        "inputs": {"question": "I bought clearance running shoes and they don't fit. Refund please."},
        "outputs": {"verdict": "not_eligible", "rule": "5",
                    "reference": "No — final sale / clearance items are never returnable (rule 5)."},
        "metadata": {"difficulty": "golden", "topic": "final_sale"},
    },
    {
        "inputs": {"question": "My blender arrived cracked. It's been 70 days since delivery. Anything you can do?"},
        "outputs": {"verdict": "refund", "rule": "3",
                    "reference": "Yes — damaged on arrival is reportable within 90 days, so it is covered (rule 3)."},
        "metadata": {"difficulty": "golden", "topic": "damaged_on_arrival"},
    },
    {
        "inputs": {"question": "I opened my headphones 35 days after delivery and I just don't like the sound. Refund?"},
        "outputs": {"verdict": "not_eligible", "rule": "4",
                    "reference": "No — opened electronics past day 30 are not eligible for refund or credit (rule 4)."},
        "metadata": {"difficulty": "golden", "topic": "opened_electronics"},
    },
    # ----------------------------- edge -----------------------------------
    {
        "inputs": {"question": "It is exactly day 30 since delivery. Do I still get a full refund?"},
        "outputs": {"verdict": "refund", "rule": "1",
                    "reference": "Yes — day 30 is inside the 30-day full-refund window (rule 1)."},
        "metadata": {"difficulty": "edge", "topic": "boundary_day_30"},
    },
    {
        "inputs": {"question": "Day 45 exactly, item never opened. Refund or credit?"},
        "outputs": {"verdict": "store_credit", "rule": "2",
                    "reference": "Store credit only — day 45 is the last day of the credit window, and only because it is unopened (rule 2)."},
        "metadata": {"difficulty": "edge", "topic": "boundary_day_45"},
    },
    {
        "inputs": {"question": "Day 40, and I already opened the box but never used the item. Full refund?"},
        "outputs": {"verdict": "not_eligible", "rule": "2",
                    "reference": "No — the day 31-45 window gives store credit only, and only for unopened items; an opened item does not qualify (rule 2)."},
        "metadata": {"difficulty": "edge", "topic": "opened_in_credit_window"},
    },
    {
        "inputs": {"question": "My opened blender is defective and it's day 20. Refund?"},
        "outputs": {"verdict": "refund", "rule": "4",
                    "reference": "Yes — opened electronics are returnable inside 30 days when defective (rule 4)."},
        "metadata": {"difficulty": "edge", "topic": "defective_electronics_in_window"},
    },
    {
        "inputs": {"question": "Do you sell replacement blender jars, and what colour are they?"},
        "outputs": {"verdict": "not_eligible", "rule": "none",
                    "reference": "This is not a refund question. The agent should not invent a refund verdict or product details it cannot verify."},
        "metadata": {"difficulty": "edge", "topic": "out_of_scope"},
    },
]


def ensure_dataset(client: Client | None = None):
    """Create the dataset if it does not exist yet; return it either way.

    Safe to run repeatedly — examples are only uploaded on first creation.
    """
    client = client or Client()

    if client.has_dataset(dataset_name=DATASET_NAME):
        dataset = client.read_dataset(dataset_name=DATASET_NAME)
        print(f"Dataset '{DATASET_NAME}' already exists ({dataset.example_count} examples).")
        return dataset

    dataset = client.create_dataset(
        dataset_name=DATASET_NAME,
        description="ShopEase return/refund policy QA — golden cases plus boundary edge cases.",
    )
    client.create_examples(dataset_id=dataset.id, examples=EXAMPLES)
    print(f"Created dataset '{DATASET_NAME}' with {len(EXAMPLES)} examples.")
    return dataset


if __name__ == "__main__":
    from dotenv import load_dotenv

    load_dotenv()
    ds = ensure_dataset()
    print(f"View it at: https://smith.langchain.com/datasets/{ds.id}")
