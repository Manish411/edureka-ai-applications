# Module 6, Demo 4: Grounded RAG with LangChain and LangGraph

Retrieves relevant passages from local ShopEase policy Markdown files (`data/*.md`) stored in Chroma, then routes through a LangGraph evidence-score gate (`RETRIEVAL_SCORE_THRESHOLD`) to either a Groq answer with source citations (`generate`) or an abstention (`abstain`) when retrieval evidence is weak.

## Pipeline

```text
Markdown policy files (data/*.md)
   -> split into overlapping chunks with source metadata
   -> local sentence embeddings (sentence-transformers/all-MiniLM-L6-v2)
   -> persistent Chroma vector store (chroma_store/)

Question -> same embedding model -> top-k retrieval -> evidence score gate
                                                   | score >= threshold
                                                   v
                                 question + retrieved chunks -> Groq answer + citations
                                                   |
                                                   | score < threshold
                                                   v
                                                 abstain
```

## Setup & Run (PowerShell)

From `Module_6\runnable_demos\demo_4_rag_langgraph`:

```powershell
# 1. Configure .env (copy .env.example to .env and set GROQ_API_KEY)
Copy-Item .env.example .env

# 2. Index the policy documents into Chroma
.\.venv\Scripts\python.exe ingest.py

# 3. Run the terminal walkthrough (in-scope & out-of-scope sample questions)
$env:PYTHONIOENCODING = 'utf-8'
.\.venv\Scripts\python.exe run_demo.py

# 4. Launch the Streamlit UI
.\.venv\Scripts\python.exe -m streamlit run app.py --server.port 8504
```

To rebuild the index after editing or adding policy files in `data/`, re-run `ingest.py` before starting the app.
