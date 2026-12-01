"""Character n-gram similarity (Jaccard of n-gram sets).

Useful for fuzzy de-duplication of strings, "how close are these two
snippets" questions and heuristic malware-config matching. Pure Python,
works on any text without language-specific tokenizers.
"""
from __future__ import annotations


def ngram_similarity(a: str, b: str, n: int = 3) -> float:
    """Jaccard similarity of the character n-gram sets of a and b.

    Returns 1.0 when both inputs are empty, 0.0 when one is empty,
    otherwise |G(a) & G(b)| / |G(a) | G(b)| in [0.0, 1.0].
    """
    if n <= 0:
        raise ValueError("n must be >= 1")

    def grams(s: str) -> set:
        return {s[i:i + n] for i in range(max(0, len(s) - n + 1))}

    ga, gb = grams(a), grams(b)
    if not ga and not gb:
        return 1.0
    if not ga or not gb:
        return 0.0
    return len(ga & gb) / len(ga | gb)


def best_match(query: str, candidates, n: int = 3,
               threshold: float = 0.0, gram: int = 3) -> list:
    """Rank *candidates* by n-gram similarity to *query*.

    Returns [{"index", "text", "similarity"}] sorted descending, keeping
    only ties above *threshold* and capping at *n* entries. The lookup
    behind "which existing string is this new one a near-duplicate of?"
    """
    scored = []
    for i, cand in enumerate(candidates):
        sim = ngram_similarity(query, cand, n=gram)
        if sim > threshold:
            scored.append({"index": i, "text": cand,
                           "similarity": round(sim, 4)})
    scored.sort(key=lambda r: (-r["similarity"], r["index"]))
    return scored[:n]


def similarity_matrix(items, gram: int = 3) -> list:
    """Pairwise similarity matrix for *items*.

    Returns a list of rows, each row a list of floats, symmetric with a
    1.0 diagonal. Handy for spotting clusters of near-duplicate
    snippets in a corpus before deduplicating.
    """
    n = len(items)
    rows = [[0.0] * n for _ in range(n)]
    for i in range(n):
        rows[i][i] = 1.0
        for j in range(i + 1, n):
            s = round(ngram_similarity(items[i], items[j], n=gram), 4)
            rows[i][j] = rows[j][i] = s
    return rows
