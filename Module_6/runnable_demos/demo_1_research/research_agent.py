from research_tools import build_agent

agent = build_agent()
print("Research Assistant (type 'quit' to exit)\n")
while True:
    question = input("Ask a question: ").strip()
    if question.lower() in ("quit", "exit"):
        print("Goodbye!")
        break
    if not question:
        continue
    print("\nWorking on it...\n")
    result = agent.invoke({"messages": [{"role": "user", "content": question}]})
    print("=" * 60)
    print("FINAL ANSWER")
    print("=" * 60)
    print(result["messages"][-1].content)
    print("=" * 60 + "\n")
