"""Demo 1 -- testing individual nodes in isolation (Topic 13).

Each node is a plain function, so we can call it with a hand-made state dict
without compiling the whole graph. Run: python -m pytest test_nodes.py
"""
from triage_graph import classify, make_specialist, REFUND_PERSONA


def test_classify_returns_valid_category():
    out = classify({"message": "I want my money back for a broken blender",
                    "category": "", "reply": ""})
    assert out["category"] in (
        "order_status", "refund_policy", "shipping", "product_defect", "other")


def test_refund_specialist_produces_reply():
    specialist = make_specialist(REFUND_PERSONA)
    out = specialist({"message": "Opened blender, day 35, is it refundable?",
                      "category": "refund_policy", "reply": ""})
    assert isinstance(out["reply"], str) and out["reply"]
