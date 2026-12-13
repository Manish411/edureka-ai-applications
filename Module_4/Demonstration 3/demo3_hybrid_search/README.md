# Module 4 — Demo 3: Hybrid Search (BM25 + Semantic Vectors & RRF)

## Objective
Compare **keyword search (BM25)**, **dense semantic search (cosine similarity)**, **weighted hybrid fusion**, and **Reciprocal Rank Fusion (RRF)** across keyword-heavy, paraphrased, and mixed customer queries.

## How the Code Works
- **`shopease_common.py`**: Supplies `FAQ_DOCUMENTS` and `embed_texts()` (`all-MiniLM-L6-v2`).
- **`demo3_hybrid_search.py`**:
  - `tokenize()` & `BM25_INDEX`: Strips apostrophes/stopwords and builds a `BM25Okapi` index over `FAQ_DOCUMENTS`.
  - `semantic_scores()`: Computes dot-product cosine similarity against L2-normalized `DOC_EMBEDDINGS`.
  - `hybrid_scores()`: Min-max normalizes both score distributions via `normalize()` and blends them with `HYBRID_ALPHA = 0.5`.
  - `reciprocal_rank_fusion()`: Combines rankings using `1 / (k + rank)` (`k=60`) without relying on raw score calibration.
  - `main()`: Evaluates three query styles (`keyword-heavy`, `semantic paraphrase`, `mixed`) and prints the top 3 matches for each method.

## Environment & Prerequisites
- **Python:** Virtual environment in `venv/` (`requirements.txt`: `rank-bm25`, `numpy`, `sentence-transformers`)
- **API Keys:** None required (runs 100% locally)

## How to Run (PowerShell)
```powershell
cd "Module_4\Demonstration 3\demo3_hybrid_search"
$env:PYTHONIOENCODING = 'utf-8'
.\venv\Scripts\python.exe demo3_hybrid_search.py
```
*(If setting up from scratch: `py -m venv venv`, `.\venv\Scripts\python.exe -m pip install -r requirements.txt`.)*
