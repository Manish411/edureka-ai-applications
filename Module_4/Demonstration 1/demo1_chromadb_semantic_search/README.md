# Module 4 — Demo 1: ChromaDB CRUD, Metadata Filtering & Semantic Search

## Objective
Demonstrate persistent vector storage with **ChromaDB**—covering collection creation, document updates/deletes (CRUD), metadata filtering, and why semantic embedding search outperforms naive keyword matching on paraphrased customer queries.

## How the Code Works
- **`shopease_common.py`**: Defines `FAQ_DOCUMENTS` (ShopEase FAQ corpus with `id`, `category`, `text`) and `embed_texts()`, which caches and runs the local `sentence-transformers` model (`all-MiniLM-L6-v2`, 384 dimensions).
- **`demo1_chromadb_semantic_search.py`**:
  - `build_collection()`: Initializes `chromadb.PersistentClient(path="./chroma_store")`, recreates the `shopease_faq` collection, and inserts embeddings, documents, and `category` metadata.
  - `demo_crud()`: Updates `faq-004` with broadened text/embeddings and deletes `faq-018`, verifying document counts and fetched state.
  - `demo_metadata_filtering()`: Queries with `where={"category": "returns_refunds"}` to constrain semantic search by metadata.
  - `demo_semantic_vs_keyword()`: Compares Chroma cosine/vector results against `keyword_baseline()` (word overlap) on four realistic customer questions.

## Environment & Prerequisites
- **Python:** Virtual environment in `venv/` (`requirements.txt`: `chromadb`, `sentence-transformers`, etc.)
- **API Keys:** None required (runs 100% locally using `all-MiniLM-L6-v2`)

## How to Run (PowerShell)
```powershell
cd "Module_4\Demonstration 1\demo1_chromadb_semantic_search"
$env:PYTHONIOENCODING = 'utf-8'
.\venv\Scripts\python.exe demo1_chromadb_semantic_search.py
```
*(If setting up from scratch: `py -m venv venv`, `.\venv\Scripts\python.exe -m pip install -r requirements.txt`.)*
