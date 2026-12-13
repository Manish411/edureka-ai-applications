from triage_graph import graph

SAMPLES = [
    "Where is my order SE-4471? It was due Tuesday.",
    "My blender stopped working; I opened it 35 days ago. Can I get a refund?",
    "The package arrived soaked and the box was crushed.",
]


def run(message: str) -> dict:
    return graph.invoke({"message": message, "category": "", "reply": ""})


def main():
    for msg in SAMPLES:
        result = run(msg)
        print("=" * 72)
        print(f"CUSTOMER : {msg}")
        print(f"CATEGORY : {result['category']}")
        print(f"REPLY    : {result['reply']}\n")


if __name__ == "__main__":
    main()
