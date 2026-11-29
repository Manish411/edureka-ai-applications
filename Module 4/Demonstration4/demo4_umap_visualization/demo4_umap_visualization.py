from itertools import combinations

import matplotlib.pyplot as plt
import numpy as np
import umap

from shopease_common import FAQ_DOCUMENTS, embed_texts

OUTPUT_PATH = "embedding_clusters.png"
CATEGORY_COLORS = {
    "returns_refunds": "#c0392b",
    "shipping_delivery": "#2980b9",
    "product_support": "#27ae60",
    "account_billing": "#8e44ad",
}


def project_to_2d(embeddings: np.ndarray) -> np.ndarray:
    # n_neighbors must be smaller than the corpus size; this corpus is small
    # (18 FAQ entries) so we use a low value rather than UMAP's default (15),
    # which trades a bit of global structure for stability on small data.
    reducer = umap.UMAP(n_neighbors=5, min_dist=0.3, random_state=42)
    return reducer.fit_transform(embeddings)


def plot_clusters(coords_2d: np.ndarray, categories: list[str]) -> None:
    fig, ax = plt.subplots(figsize=(8, 6))
    for category, color in CATEGORY_COLORS.items():
        mask = [c == category for c in categories]
        ax.scatter(
            coords_2d[mask, 0],
            coords_2d[mask, 1],
            label=category,
            color=color,
            s=80,
            edgecolors="white",
            linewidths=0.5,
        )
    ax.set_title("ShopEase FAQ Corpus -- UMAP Projection of Sentence Embeddings")
    ax.set_xlabel("UMAP dimension 1")
    ax.set_ylabel("UMAP dimension 2")
    ax.legend(loc="best", fontsize=9)
    fig.tight_layout()
    fig.savefig(OUTPUT_PATH, dpi=150)
    print(f"Saved plot to {OUTPUT_PATH}")


def cluster_distance_report(coords_2d: np.ndarray, categories: list[str]) -> None:
    print("\nIntra-cluster vs inter-cluster distance sanity check (2D UMAP space):")
    unique_categories = sorted(set(categories))
    category_indices = {cat: [i for i, c in enumerate(categories) if c == cat] for cat in unique_categories}

    intra_distances = []
    for cat, indices in category_indices.items():
        pair_distances = [
            np.linalg.norm(coords_2d[i] - coords_2d[j]) for i, j in combinations(indices, 2)
        ]
        if pair_distances:
            avg = float(np.mean(pair_distances))
            intra_distances.append(avg)
            print(f"  {cat:>20}: avg intra-cluster distance = {avg:.3f} ({len(indices)} points)")

    inter_distances = []
    for cat_a, cat_b in combinations(unique_categories, 2):
        pair_distances = [
            np.linalg.norm(coords_2d[i] - coords_2d[j])
            for i in category_indices[cat_a]
            for j in category_indices[cat_b]
        ]
        inter_distances.append(np.mean(pair_distances))

    avg_intra = float(np.mean(intra_distances))
    avg_inter = float(np.mean(inter_distances))
    print(f"\n  Overall avg intra-cluster distance: {avg_intra:.3f}")
    print(f"  Overall avg inter-cluster distance: {avg_inter:.3f}")
    print(f"  Separation ratio (inter/intra):     {avg_inter / avg_intra:.2f}x")


def main() -> None:
    texts = [doc["text"] for doc in FAQ_DOCUMENTS]
    categories = [doc["category"] for doc in FAQ_DOCUMENTS]

    print(f"Embedding {len(texts)} FAQ documents across {len(set(categories))} categories...")
    embeddings = embed_texts(texts)

    print("Projecting to 2D with UMAP...")
    coords_2d = project_to_2d(embeddings)

    plot_clusters(coords_2d, categories)
    cluster_distance_report(coords_2d, categories)

    print("\n" + "=" * 100)
    print(
        "Takeaway: a separation ratio meaningfully above 1.0x confirms FAQ "
        "entries about the same topic land closer together than entries "
        "about different topics -- a quick, visual + numeric way to sanity "
        "check embedding quality before building retrieval on top of it."
    )


if __name__ == "__main__":
    main()
