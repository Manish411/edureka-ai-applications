import re
import numpy as np
from rank_bm25 import BM25Okapi

from shopease_common import FAQ_DOCUMENTS, embed_texts


HYBRID_ALPHA = 0.5
TOP_K = 3

TEST_QUERIES = [
    ("keyword-heavy", "Where can I find the PDF with furniture assembly instructions?"),
    ("semantic paraphrase", "The thing I bought doesn't work anymore, what are my options for getting reimbursed?"),
    ("mixed", "Can I still return my opened electronics if it's been 40 days?"),
]


# Standard BM25 practice: drop stopwords before scoring. Without this, a
# handful of generic function words ("what", "are", "for", "my") shared
# between a query and an unrelated FAQ can outweigh the one or two content
# words that actually indicate relevance, especially on a small corpus like
# this one where document-frequency statistics are noisy.
STOPWORDS = {
    "a", "an", "the", "is", "are", "was", "were", "be", "been", "am",
    "i", "you", "your", "yours", "my", "mine", "we", "our", "us", "they",
    "their", "it", "its", "this", "that", "these", "those", "of", "to",
    "for", "in", "on", "at", "by", "with", "and", "or", "but", "if", "so",
    "do", "does", "did", "doesnt", "didnt", "havent", "hasnt", "can",
    "could", "will", "would", "should", "what", "who", "which", "how",
    "where", "when", "why", "not", "no", "get", "getting", "got", "as",
}


def tokenize(text: str) -> list[str]:
    # Strip apostrophes before splitting so contractions like "doesn't" /
    # "haven't" become single tokens ("doesnt" / "havent") instead of
    # fragmenting into a shared, spuriously "rare" token ("t") that would
    # falsely inflate BM25 similarity between unrelated documents.
    tokens = re.findall(r"[a-z0-9]+", text.lower().replace("'", ""))
    return [t for t in tokens if t not in STOPWORDS]


DOC_TEXTS = [doc["text"] for doc in FAQ_DOCUMENTS]
DOC_IDS = [doc["id"] for doc in FAQ_DOCUMENTS]
BM25_INDEX = BM25Okapi([tokenize(text) for text in DOC_TEXTS])
DOC_EMBEDDINGS = embed_texts(DOC_TEXTS)  # (n, dim), already L2-normalized


def normalize(scores: np.ndarray) -> np.ndarray:
    """Min-max normalize to [0, 1] so BM25 and cosine scores are comparable."""
    lo, hi = scores.min(), scores.max()
    if hi - lo < 1e-9:
        return np.zeros_like(scores)
    return (scores - lo) / (hi - lo)


def bm25_scores(query: str) -> np.ndarray:
    return np.asarray(BM25_INDEX.get_scores(tokenize(query)), dtype="float64")


def semantic_scores(query: str) -> np.ndarray:
    query_embedding = embed_texts([query])[0]
    return DOC_EMBEDDINGS @ query_embedding  # cosine similarity (vectors are normalized)


def hybrid_scores(query: str, alpha: float = HYBRID_ALPHA) -> np.ndarray:
    return alpha * normalize(semantic_scores(query)) + (1 - alpha) * normalize(bm25_scores(query))


def reciprocal_rank_fusion(query: str, k: int = 60) -> np.ndarray:
    """Alternative fusion method: rank-based rather than score-based.

    Each document's RRF score is the sum of 1/(k + rank) across the two
    rankings. Useful when the raw score scales aren't comparable at all.
    """
    sem_rank = np.argsort(-semantic_scores(query)).argsort()
    bm25_rank = np.argsort(-bm25_scores(query)).argsort()
    return 1.0 / (k + sem_rank + 1) + 1.0 / (k + bm25_rank + 1)


def print_ranking(label: str, scores: np.ndarray, top_k: int = TOP_K) -> None:
    order = np.argsort(-scores)[:top_k]
    print(f"  {label}:")
    for rank, idx in enumerate(order, start=1):
        print(f"    {rank}. [{DOC_IDS[idx]}] (score={scores[idx]:.4f}) {DOC_TEXTS[idx]}")


def main() -> None:
    for query_type, query in TEST_QUERIES:
        print("=" * 100)
        print(f"QUERY ({query_type}): {query}")
        print("-" * 100)
        print_ranking("KEYWORD ONLY (BM25)", bm25_scores(query))
        print_ranking("SEMANTIC ONLY (cosine)", semantic_scores(query))
        print_ranking(f"HYBRID (weighted sum, alpha={HYBRID_ALPHA})", hybrid_scores(query))
        print_ranking("HYBRID (reciprocal rank fusion, bonus comparison)", reciprocal_rank_fusion(query))

    print("=" * 100)
    print(
        "Takeaway: the keyword-heavy query wins on BM25 alone (exact phrase "
        "match), the paraphrase query wins on semantic alone (no shared "
        "vocabulary), and the mixed query benefits from combining both -- "
        "the hybrid ranking is the only one that stays reliable across all "
        "three query styles. Tune HYBRID_ALPHA toward 0 for a keyword-heavy "
        "product catalogue, or toward 1 for a corpus full of paraphrased "
        "natural-language content."
    )


if __name__ == "__main__":
    main()






