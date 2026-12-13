# Module 6, Demo 4: Grounded RAG with LangChain and LangGraph

## Objective
Retrieve relevant passages from local ShopEase policy Markdown files (`data/*.md`) stored in Chroma, then route through a LangGraph evidence-score gate (`RETRIEVAL_SCORE_THRESHOLD`) to either a Groq answer with source citations (`generate`) or an abstention (`abstain`) when retrieval evidence is weak.

## How the Code Works
- **`ingest.py`**: `load_source_documents()` reads `data/*.md`, splits them with `RecursiveCharacterTextSplitter(chunk_size=420, chunk_overlap=70)`, embeds chunks locally using `sentence-transformers/all-MiniLM-L6-v2` (`get_embeddings()`), and persists vectors + `source` metadata to `chroma_store/`.
- **`rag_graph.py`**:
  - `RAGState(TypedDict)`: Tracks `question`, `retrieved`, `max_score`, `route`, and `answer`.
  - `retrieve_context()`: Runs `similarity_search_with_relevance_scores(..., k=4)` and routes to `"generate"` if any chunk meets `SCORE_THRESHOLD` (default `0.25`), or `"abstain"` otherwise.
  - `generate_grounded_answer()` & `abstain()`: Either calls `ChatGroq` (`MODEL_NAME`, default `openai/gpt-oss-120b`) citing `[filename]` or returns a safe out-of-scope response.
- **`run_demo.py` & `app.py`**: Execute sample questions in the terminal or provide an interactive Streamlit UI displaying retrieved chunks and scores.
- **Environment:** Python 3.14 (`.venv` with `requirements.txt`), `GROQ_API_KEY` in `.env`.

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

From `demo_4_rag_langgraph`:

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
