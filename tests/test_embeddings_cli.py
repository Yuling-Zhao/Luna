import subprocess
import sys
import json

import build_embeddings
from lrz_docs.corpus_io import read_jsonl


def test_embedding_builder_requires_api_key(tmp_path):
    chunks = tmp_path / "chunks.jsonl"
    chunks.write_text('{"chunk_id":"a#0001","text":"2FA recovery token"}\n', encoding="utf-8")
    result = subprocess.run(
        [
            sys.executable,
            "skills/lrz-linux-cluster/scripts/build_embeddings.py",
            "--corpus-dir",
            str(tmp_path),
        ],
        text=True,
        capture_output=True,
        check=False,
        env={},
    )
    assert result.returncode == 2
    assert "OPENAI_API_KEY is required" in result.stderr


def test_embedding_builder_rejects_invalid_batch_size(tmp_path, monkeypatch, capsys):
    monkeypatch.setenv("OPENAI_API_KEY", "test-key")
    monkeypatch.setattr(
        sys,
        "argv",
        [
            "build_embeddings.py",
            "--corpus-dir",
            str(tmp_path),
            "--batch-size",
            "0",
        ],
    )

    assert build_embeddings.main() == 2
    assert "batch-size must be positive" in capsys.readouterr().err


def test_embedding_builder_rejects_empty_source_group(tmp_path, monkeypatch, capsys):
    (tmp_path / "chunks.jsonl").write_text(
        json.dumps({"chunk_id": "a#0001", "source_group": "other", "text": "2FA"}) + "\n",
        encoding="utf-8",
    )
    monkeypatch.setenv("OPENAI_API_KEY", "test-key")
    monkeypatch.setattr(
        sys,
        "argv",
        [
            "build_embeddings.py",
            "--corpus-dir",
            str(tmp_path),
            "--source-group",
            "linux-cluster",
        ],
    )

    assert build_embeddings.main() == 2
    assert "No chunks found for source group" in capsys.readouterr().err


def test_embedding_builder_rejects_embedding_count_mismatch(tmp_path, monkeypatch, capsys):
    (tmp_path / "chunks.jsonl").write_text(
        json.dumps(
            {
                "chunk_id": "a#0001",
                "source_group": "linux-cluster",
                "title": "Access",
                "url": "https://doku.lrz.de/access.html",
                "text": "2FA",
            }
        )
        + "\n",
        encoding="utf-8",
    )
    monkeypatch.setenv("OPENAI_API_KEY", "test-key")
    monkeypatch.setattr(build_embeddings, "embed_texts", lambda api_key, texts, model: [])
    monkeypatch.setattr(sys, "argv", ["build_embeddings.py", "--corpus-dir", str(tmp_path)])

    assert build_embeddings.main() == 2
    assert "Embedding count mismatch" in capsys.readouterr().err


def test_embedding_builder_writes_vectors_and_metadata(tmp_path, monkeypatch):
    (tmp_path / "chunks.jsonl").write_text(
        json.dumps(
            {
                "chunk_id": "a#0001",
                "source_group": "linux-cluster",
                "title": "Access",
                "url": "https://doku.lrz.de/access.html",
                "text": "2FA",
            }
        )
        + "\n",
        encoding="utf-8",
    )
    monkeypatch.setenv("OPENAI_API_KEY", "test-key")
    monkeypatch.setattr(build_embeddings, "embed_texts", lambda api_key, texts, model: [[1.0, 0.0]])
    monkeypatch.setattr(sys, "argv", ["build_embeddings.py", "--corpus-dir", str(tmp_path)])

    assert build_embeddings.main() == 0

    vectors = read_jsonl(tmp_path / "embeddings" / "linux-cluster.openai.text-embedding-3-small.vectors.jsonl")
    metadata = read_jsonl(tmp_path / "embeddings" / "linux-cluster.openai.text-embedding-3-small.metadata.jsonl")
    assert vectors == [{"chunk_id": "a#0001", "embedding": [1.0, 0.0]}]
    assert metadata[0]["provider"] == "openai"
