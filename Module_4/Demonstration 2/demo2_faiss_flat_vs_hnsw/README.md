# Module 4 — Demo 2: FAISS Exact (`IndexFlatL2`) vs. Approximate (`IndexHNSWFlat`) Benchmark

## Objective
Benchmark **exact vector search** (`IndexFlatL2`) against **approximate nearest-neighbor search** (`IndexHNSWFlat`) in FAISS and measure how tuning `efSearch` trades a tiny amount of `recall@10` for major query-latency speedups.

## How the Code Works
- **`shopease_common.py`**: Provides `EMBEDDING_DIM = 384` to match typical sentence embeddings.
- **`demo2_faiss_benchmark.py`**:
  - `make_clustered_vectors()`: Generates 20,000 L2-normalized 384-D corpus vectors and 200 query vectors grouped around 200 topic clusters (mimicking real embedding geometry rather than uniform noise).
  - `build_flat_index()` & `build_hnsw_index()`: Builds `faiss.IndexFlatL2` (ground truth) and `faiss.IndexHNSWFlat` (`M=32`, `efConstruction=200`).
  - `time_search()` & `recall_at_k()`: Measures exact baseline latency and loops over `EF_SEARCH_SETTINGS = [8, 16, 32, 64, 128, 256]`, printing average ms/query, `recall@10`, and speedup vs. Flat.

## Environment & Prerequisites
- **Python:** Virtual environment in `venv/` (`requirements.txt`: `faiss-cpu`, `numpy`, etc.)
- **API Keys:** None required (runs 100% locally)

## How to Run (PowerShell)
```powershell
cd "Module_4\Demonstration 2\demo2_faiss_flat_vs_hnsw"
.\venv\Scripts\python.exe demo2_faiss_benchmark.py
```
*(If setting up from scratch: `py -m venv venv`, `.\venv\Scripts\python.exe -m pip install -r requirements.txt`.)*
