

import time

import faiss
import numpy as np

from shopease_common import EMBEDDING_DIM

CORPUS_SIZE = 20_000
NUM_QUERIES = 200
NUM_CLUSTERS = 200
CLUSTER_NOISE_STD = 0.08
TOP_K = 10
HNSW_M = 32
HNSW_EF_CONSTRUCTION = 200
EF_SEARCH_SETTINGS = [8, 16, 32, 64, 128, 256]

rng = np.random.default_rng(seed=42)


def normalize_rows(vectors: np.ndarray) -> np.ndarray:
    return vectors / np.linalg.norm(vectors, axis=1, keepdims=True)


def make_clustered_vectors(n: int, dim: int, centers: np.ndarray) -> np.ndarray:
    """Sample n vectors scattered around random cluster centers, then
    re-normalize to the unit sphere.

    Real sentence embeddings aren't uniformly spread through space -- they
    cluster by topic/meaning. Pure uniform-random vectors have almost no
    such structure (every point is roughly equidistant from every other in
    384 dimensions), which makes approximate search look far worse than it
    performs in practice. Sampling around cluster centers instead gives
    HNSW real neighbourhoods to exploit, like a real embedding corpus would.
    """
    cluster_choice = rng.integers(0, len(centers), size=n)
    noise = rng.standard_normal((n, dim)).astype("float32") * CLUSTER_NOISE_STD
    vectors = centers[cluster_choice] + noise
    return normalize_rows(vectors).astype("float32")


def build_flat_index(corpus: np.ndarray) -> tuple[faiss.IndexFlatL2, float]:
    start = time.perf_counter()
    index = faiss.IndexFlatL2(EMBEDDING_DIM)
    index.add(corpus)
    build_time = time.perf_counter() - start
    return index, build_time


def build_hnsw_index(corpus: np.ndarray) -> tuple[faiss.IndexHNSWFlat, float]:
    start = time.perf_counter()
    index = faiss.IndexHNSWFlat(EMBEDDING_DIM, HNSW_M)
    index.hnsw.efConstruction = HNSW_EF_CONSTRUCTION
    index.add(corpus)
    build_time = time.perf_counter() - start
    return index, build_time


def time_search(index, queries: np.ndarray, k: int) -> tuple[np.ndarray, float]:
    start = time.perf_counter()
    _, neighbours = index.search(queries, k)
    elapsed = time.perf_counter() - start
    return neighbours, elapsed


def recall_at_k(ground_truth: np.ndarray, candidate: np.ndarray) -> float:
    """Fraction of ground-truth top-k neighbours also found by the candidate index."""
    hits = 0
    for gt_row, cand_row in zip(ground_truth, candidate):
        hits += len(set(gt_row.tolist()) & set(cand_row.tolist()))
    return hits / (ground_truth.shape[0] * ground_truth.shape[1])


def main() -> None:
    print("=" * 100)
    print(f"Building synthetic corpus: {CORPUS_SIZE} vectors x {EMBEDDING_DIM} dims "
          f"({NUM_CLUSTERS} topic clusters, mimicking real embedding structure)")
    cluster_centers = normalize_rows(rng.standard_normal((NUM_CLUSTERS, EMBEDDING_DIM)).astype("float32"))
    corpus = make_clustered_vectors(CORPUS_SIZE, EMBEDDING_DIM, cluster_centers)
    queries = make_clustered_vectors(NUM_QUERIES, EMBEDDING_DIM, cluster_centers)

    flat_index, flat_build_time = build_flat_index(corpus)
    hnsw_index, hnsw_build_time = build_hnsw_index(corpus)

    print(f"Flat L2 build time:  {flat_build_time:.3f}s")
    print(f"HNSW build time:     {hnsw_build_time:.3f}s (M={HNSW_M}, efConstruction={HNSW_EF_CONSTRUCTION})")

    ground_truth, flat_query_time = time_search(flat_index, queries, TOP_K)
    flat_avg_latency_ms = (flat_query_time / NUM_QUERIES) * 1000
    print(f"\nFlat L2 (ground truth): {NUM_QUERIES} queries in {flat_query_time:.4f}s "
          f"({flat_avg_latency_ms:.4f} ms/query avg), recall@{TOP_K}=1.0000 (exact)")

    print("\n" + "-" * 100)
    print(f"{'efSearch':>10} | {'avg latency (ms)':>18} | {'recall@' + str(TOP_K):>12} | {'speedup vs Flat':>16}")
    print("-" * 100)
    for ef_search in EF_SEARCH_SETTINGS:
        hnsw_index.hnsw.efSearch = ef_search
        hnsw_neighbours, hnsw_query_time = time_search(hnsw_index, queries, TOP_K)
        avg_latency_ms = (hnsw_query_time / NUM_QUERIES) * 1000
        recall = recall_at_k(ground_truth, hnsw_neighbours)
        speedup = flat_query_time / hnsw_query_time
        print(f"{ef_search:>10} | {avg_latency_ms:>18.4f} | {recall:>12.4f} | {speedup:>15.2f}x")

    print("=" * 100)
    print(
        "Takeaway: HNSW trades a small amount of recall for a large latency "
        "win over exact Flat L2 search, and that trade-off is tunable via "
        "efSearch -- low efSearch is fastest but least accurate, high "
        "efSearch approaches Flat's recall at a higher (but still much "
        "lower than Flat's) latency. For a corpus this size, Flat L2 is "
        "still viable; the gap widens dramatically as corpus size grows "
        "further, which is when HNSW becomes necessary rather than optional."
    )


if __name__ == "__main__":
    main()
