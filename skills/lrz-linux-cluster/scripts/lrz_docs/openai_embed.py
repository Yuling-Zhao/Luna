from __future__ import annotations

import json
from urllib.request import Request, urlopen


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
    with urlopen(request, timeout=60) as response:
        data = json.loads(response.read().decode("utf-8"))
    return [item["embedding"] for item in sorted(data["data"], key=lambda item: item["index"])]
