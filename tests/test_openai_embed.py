from urllib.error import URLError

import pytest

from lrz_docs.openai_embed import EmbeddingError, embed_texts


def test_embed_texts_wraps_request_failures(monkeypatch):
    def fail_urlopen(request, timeout):
        raise URLError("network unavailable")

    monkeypatch.setattr("lrz_docs.openai_embed.urlopen", fail_urlopen)

    with pytest.raises(EmbeddingError, match="OpenAI embeddings request failed"):
        embed_texts("test-key", ["2FA recovery"], "text-embedding-3-small")
