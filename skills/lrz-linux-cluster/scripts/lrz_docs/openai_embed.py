from __future__ import annotations

import json
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen


class EmbeddingError(RuntimeError):
    """Raised when an embedding request cannot return usable vectors."""


def embed_texts(api_key: str, texts: list[str], model: str = "text-embedding-3-small") -> list[list[float]]:
    payload = json.dumps({"model": model, "input": texts, "encoding_format": "float"}).encode("utf-8")
    request = Request(
        "https://api.openai.com/v1/embeddings",
        data=payload,
        headers={
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json",
        },
        method="POST",
    )
    try:
        with urlopen(request, timeout=60) as response:
            data = json.loads(response.read().decode("utf-8"))
        return [item["embedding"] for item in sorted(data["data"], key=lambda item: item["index"])]
    except (HTTPError, URLError, TimeoutError, KeyError, TypeError, json.JSONDecodeError) as exc:
        raise EmbeddingError(f"OpenAI embeddings request failed: {exc}") from exc
