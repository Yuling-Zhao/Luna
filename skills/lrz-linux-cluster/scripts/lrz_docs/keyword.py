from __future__ import annotations

import re


def tokenize(text: str) -> list[str]:
    return re.findall(r"[A-Za-z0-9_.-]+", text.lower())


def keyword_score(query: str, text: str) -> float:
    terms = tokenize(query)
    if not terms:
        return 0.0
    haystack = tokenize(text)
    counts: dict[str, int] = {}
    for token in haystack:
        counts[token] = counts.get(token, 0) + 1
    score = 0.0
    lower_text = text.lower()
    for term in terms:
        score += counts.get(term, 0)
        if term in lower_text:
            score += 0.5
    return score / len(terms)
