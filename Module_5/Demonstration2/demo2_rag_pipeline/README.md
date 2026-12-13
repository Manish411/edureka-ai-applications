# Module 5 — Demo 2: End-to-End PDF RAG Pipeline (Chroma + Groq)

## Objective
Build a complete Retrieval-Augmented Generation (RAG) pipeline that ingests ShopEase PDF policy documents into a persistent Chroma vector database and answers customer questions strictly from retrieved policy chunks (refusing to guess when out of scope).

## How the Code Works
- **`shopease_common.py`**: Configures `ChatGroq` (`get_llm()`), local HuggingFace embeddings (`sentence-transformers/all-MiniLM-L6-v2` via `get_embeddings()`), and `PERSIST_DIRECTORY` (`chroma_kb/`).
- **`ingest.py`**:
  - `load_documents()`: Loads `knowledge_base/*.pdf` (`returns_and_refunds.pdf`, `shipping_and_delivery.pdf`, `warranty_and_repairs.pdf`) using `PyPDFLoader` and normalizes `metadata["source"]` to the filename.
  - `main()`: Splits pages with `RecursiveCharacterTextSplitter(chunk_size=500, chunk_overlap=75)`, resets the Chroma collection, and persists all embedded chunks to `chroma_kb/`.
- **`demo2_rag_cli.py` & `app.py`**: Build an LCEL RAG chain (`{"context": retriever | format_docs, "question": RunnablePassthrough()} | PROMPT | get_llm() | StrOutputParser()`) with `k=4` retrieval, tested via CLI and Streamlit UI.

## Environment & Prerequisites
- **Python:** Virtual environment in `venv/` with `requirements.txt` (`langchain-chroma`, `langchain-community`, `langchain-huggingface`, `langchain-groq`, `pypdf`, `streamlit`, `python-dotenv`)
- **Configuration:** Copy `.env.example` to `.env` and set `GROQ_API_KEY`

## How to Run (PowerShell)
```powershell
cd "Module_5\Demonstration2\demo2_rag_pipeline"
Copy-Item .env.example .env
# Edit .env and set GROQ_API_KEY
$env:PYTHONIOENCODING = 'utf-8'
.\venv\Scripts\python.exe ingest.py
.\venv\Scripts\python.exe demo2_rag_cli.py
.\venv\Scripts\python.exe -m streamlit run app.py --server.port 8522
```
*(Run `ingest.py` first—it creates the shared `chroma_kb/` database also used by Demo 3.)*
