# Module 5 — Demo 3: Baseline vs. Multi-Query Retrieval Comparison

## Objective
Compare **standard single-query vector retrieval** against **`MultiQueryRetriever`** (which uses an LLM to generate multiple rephrased search queries) on colloquial customer questions that do not match formal policy wording.

## How the Code Works
- **`shopease_common.py`**: Points `SHARED_PERSIST_DIRECTORY` to Demo 2's persisted Chroma store (`Module_5/Demonstration2/demo2_rag_pipeline/chroma_kb`) and provides `get_llm()` and `get_embeddings()`.
- **`demo3_retrieval_comparison_cli.py` & `app.py`**:
  - `create_retrievers()`: Opens the shared Chroma collection and builds both a baseline `as_retriever` and a `MultiQueryRetriever.from_llm(...)`.
  - `answer_with()`: Runs the identical LCEL prompt/LLM/parser chain over each retriever's returned documents (`chunk_key()` deduplicates/compares retrieved chunks) so learners see how query expansion improves recall without changing the generator prompt.

## Environment & Prerequisites
- **Python:** Virtual environment in `venv/` with `requirements.txt` (`langchain-classic`, `langchain-chroma`, `langchain-huggingface`, `langchain-groq`, `streamlit`, `python-dotenv`)
- **Prerequisite:** Run `ingest.py` in `Module_5\Demonstration2\demo2_rag_pipeline` first to populate `chroma_kb/`.
- **Configuration:** Copy `.env.example` to `.env` and set `GROQ_API_KEY`

## How to Run (PowerShell)
```powershell
cd "Module_5\Demonstration3\demo3_multiquery_retrieval"
Copy-Item .env.example .env
# Edit .env and set GROQ_API_KEY
$env:PYTHONIOENCODING = 'utf-8'
.\venv\Scripts\python.exe demo3_retrieval_comparison_cli.py
.\venv\Scripts\python.exe -m streamlit run app.py --server.port 8523
```
