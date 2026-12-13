# Module 4 — Demo 4: UMAP Embedding Cluster Visualization

## Objective
Project 384-dimensional ShopEase FAQ embeddings down to 2D with **UMAP** to visually and numerically verify that semantically related documents cluster by topic before building retrieval on top of them.

## How the Code Works
- **`shopease_common.py`**: Supplies `FAQ_DOCUMENTS` (across 4 categories) and `embed_texts()`.
- **`demo4_umap_visualization.py`**:
  - `project_to_2d()`: Runs `umap.UMAP(n_neighbors=5, min_dist=0.3, random_state=42)` on the 18 FAQ embeddings.
  - `plot_clusters()`: Colors points by `category` (`returns_refunds`, `shipping_delivery`, `product_support`, `account_billing`) and saves the scatter plot to `embedding_clusters.png`.
  - `cluster_distance_report()`: Computes average intra-cluster vs. inter-cluster Euclidean distances and prints the separation ratio (`inter / intra`).

## Environment & Prerequisites
- **Python:** Virtual environment in `venv/` (`requirements.txt`: `umap-learn`, `matplotlib`, `numpy`, `sentence-transformers`)
- **API Keys:** None required (runs 100% locally)

## How to Run (PowerShell)
```powershell
cd "Module_4\Demonstration4\demo4_umap_visualization"
.\venv\Scripts\python.exe demo4_umap_visualization.py
```
*(Outputs `embedding_clusters.png` in the demo folder. If setting up from scratch: `py -m venv venv`, `.\venv\Scripts\python.exe -m pip install -r requirements.txt`.)*
