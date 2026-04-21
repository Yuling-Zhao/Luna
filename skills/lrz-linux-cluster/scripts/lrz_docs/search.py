from __future__ import annotations

from .keyword import keyword_score
from .vectors import cosine_similarity


def normalize_scores(values: list[float]) -> list[float]:
    if not values:
        return []
    high = max(values)
    if high <= 0:
        return [0.0 for _ in values]
    return [value / high for value in values]


def search_chunks(
    query: str,
    chunks: list[dict],
    query_vector: list[float] | None = None,
    vectors: dict[str, list[float]] | None = None,
    mode: str = "hybrid",
    limit: int = 5,
) -> list[dict]:
    if mode not in {"keyword", "semantic", "hybrid"}:
        raise ValueError("mode must be keyword, semantic, or hybrid")
    vectors = vectors or {}
    keyword_scores = [keyword_score(query, chunk.get("text", "")) for chunk in chunks]
    semantic_scores = [
        max(0.0, cosine_similarity(query_vector, vectors.get(chunk.get("chunk_id"), []))) if query_vector else 0.0
        for chunk in chunks
    ]
    keyword_norm = normalize_scores(keyword_scores)
    semantic_norm = normalize_scores(semantic_scores)

    results = []
    for index, chunk in enumerate(chunks):
        if mode == "keyword":
            combined = keyword_norm[index]
        elif mode == "semantic":
            combined = semantic_norm[index]
        else:
            combined = (0.45 * keyword_norm[index]) + (0.55 * semantic_norm[index])
        if combined <= 0:
            continue
        result = dict(chunk)
        result["keyword_score"] = keyword_scores[index]
        result["semantic_score"] = semantic_scores[index]
        result["score"] = combined
        result["snippet"] = chunk.get("text", "")[:320]
        results.append(result)
    return sorted(results, key=lambda item: item["score"], reverse=True)[:limit]
