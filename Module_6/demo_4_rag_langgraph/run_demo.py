from rag_graph import answer_question

SAMPLE_QUESTIONS = [
    "My opened headphones stopped working after 20 days. Can I return them?",
    "My package says delivered, but I do not have it. What should I do?",
    "Can you recommend a good restaurant near me?",
]

if __name__ == "__main__":
    for question in SAMPLE_QUESTIONS:
        print("\n" + "=" * 88)
        print("QUESTION:", question)
        result = answer_question(question)
        print("ROUTE:", result.get("route"))
        print("BEST RETRIEVAL SCORE:", f"{result.get('max_score', 0.0):.3f}")
        print("ANSWER:", result["answer"])
        print("SOURCES:", ", ".join(sorted({d['source'] for d in result.get('retrieved', [])})) or "none")
