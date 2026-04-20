from __future__ import annotations

import math
from pathlib import Path

from .corpus_io import read_jsonl


def cosine_similarity(left: list[float], right: list[float]) -> float:
    if len(left) != len(right) or not left:
        return 0.0
    dot = sum(a * b for a, b in zip(left, right))
    left_norm = math.sqrt(sum(a * a for a in left))
    right_norm = math.sqrt(sum(b * b for b in right))
    if left_norm == 0.0 or right_norm == 0.0:
        return 0.0
    return round(dot / (left_norm * right_norm), 10)


def load_vectors(path: str | Path) -> dict[str, list[float]]:
    return {record["chunk_id"]: record["embedding"] for record in read_jsonl(Path(path))}
