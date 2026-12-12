# Module 6, Demo 4: grounded RAG with LangChain and LangGraph

## Why this demo belongs with Module 6

The first three demos are tool-using agents: they search public web pages, query SQL, or call a weather API. This fourth demo introduces RAG: retrieve relevant passages from a knowledge base and give those passages to the language model as evidence. The model is instructed to answer from that evidence, cite the source file, or abstain when retrieval is weak.

This is a production-minded teaching example, not a production deployment. It demonstrates local persistence, chunk metadata, source attribution, a retrieval-score gate, grounded prompting, and explicit graph routing. A real deployment also needs a retrieval evaluation set, access controls, monitoring, versioned indexes, privacy review, and deployment security.

## Pipeline

```text
Markdown policy files
   -> split into overlapping chunks with source metadata
   -> local sentence embeddings (all-MiniLM-L6-v2)
   -> persistent Chroma vector store

Question -> same embedding model -> top-k retrieval -> evidence score gate
                                                   | enough evidence
                                                   v
                                 question + retrieved chunks -> Groq answer + citations
                                                   |
                                                   | weak / no evidence
                                                   v
                                                 abstain
```

LangGraph holds the workflow state and routes between `retrieve`, `generate`, and `abstain`. LangChain provides the embedding, vector-store, and chat-model integrations. This is a fixed RAG workflow: the graph controls the steps; it does not ask the model to freely select tools.

## Run in VS Code

Open this folder in VS Code and select `.venv\Scripts\python.exe` with **Python: Select Interpreter**. In the PowerShell terminal:

```powershell
.\.venv\Scripts\python.exe ingest.py
.\.venv\Scripts\python.exe -m streamlit run app.py
```

`ingest.py` rebuilds the local index from `data/*.md`. Keep it running during the session. The first indexing run downloads the embedding model; later runs load it from the local Hugging Face cache. Groq is used for answer generation. The application key is in the local `.env`, which Git ignores.

For a terminal walkthrough of an in-scope returns question, delivery question, and out-of-scope question:

```powershell
$env:PYTHONIOENCODING = 'utf-8'
.\.venv\Scripts\python.exe run_demo.py
```

To rebuild the index after editing or adding policy files, rerun `ingest.py` before launching the app.

## Suggested live teaching sequence (15–20 minutes)

1. **Start with the problem.** Ask: “How can an AI answer using our latest company policies instead of relying only on what it learned before?” Explain that retrieval brings relevant, supplied information into the model's context. That is the “augmented” part of Retrieval-Augmented Generation.
2. **Show the knowledge source.** Open `data/returns_policy.md`. Explain that the answer should be grounded in this file, and the source should be visible to the learner.
3. **Show ingestion.** In `ingest.py`, explain loading the Markdown files, splitting them into overlapping chunks, embedding chunks, and storing vectors plus metadata in Chroma. Run `python ingest.py` and point out the chunk count.
4. **Show retrieval and graph state.** In `rag_graph.py`, follow the `question`, `retrieved`, `max_score`, `route`, and `answer` fields. The retrieve node finds top-k chunks; the conditional edge chooses `generate` or `abstain`.
5. **Show grounded generation.** Explain that LangChain sends only the question and retrieved context to Groq. The prompt treats retrieved text as evidence, asks for source citations, and tells the model not to invent missing policy.
6. **Run an in-scope question.** Ask: `My opened headphones stopped working after 20 days. Can I return them?` Expand the evidence panel and connect the answer to `returns_policy.md`.
7. **Run a second policy question.** Ask: `My package says delivered, but I do not have it. What should I do?` Show how the relevant chunk changes to the shipping policy.
8. **Demonstrate abstention.** Ask: `Can you recommend a good restaurant near me?` Point out that the knowledge base has no useful evidence, so the graph takes the abstain branch instead of making up an answer.
9. **Connect to the previous demos.** Say: “Module 6's agents use tools to take actions or fetch data. Here, the central task is retrieving evidence from our own knowledge base, then generating an answer grounded in it.”

## Simple explanation for learners

> “RAG is like an open-book exam. First, we find the pages related to the question. Then we give those pages to the language model and ask it to answer from them. If we cannot find a relevant page, a reliable system says it does not know.”

## Learning outcomes

- Distinguish an ordinary LLM answer from a retrieval-grounded answer.
- Explain ingestion, chunking, embeddings, vector search, and retrieved context.
- Identify what LangChain handles and what the LangGraph workflow controls.
- Explain top-k retrieval, evidence thresholds, source attribution, and abstention.
- Compare RAG with the Module 6 web, SQL, and weather tool-agent demos.
