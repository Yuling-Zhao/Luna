import json
import subprocess
import sys


def test_search_requires_api_key_when_embeddings_exist(tmp_path):
    (tmp_path / "chunks.jsonl").write_text(
        json.dumps(
            {
                "chunk_id": "a#0001",
                "source_group": "linux-cluster",
                "title": "Access",
                "url": "https://doku.lrz.de/access.html",
                "heading_path": ["Login"],
                "text": "2FA recovery token via TAN list",
            }
        )
        + "\n",
        encoding="utf-8",
    )
    embeddings_dir = tmp_path / "embeddings"
    embeddings_dir.mkdir()
    (embeddings_dir / "linux-cluster.openai.text-embedding-3-small.vectors.jsonl").write_text(
        json.dumps({"chunk_id": "a#0001", "embedding": [1.0, 0.0]}) + "\n",
        encoding="utf-8",
    )

    result = subprocess.run(
        [
            sys.executable,
            "skills/lrz-linux-cluster/scripts/search_lrz_docs.py",
            "2FA recovery",
            "--corpus-dir",
            str(tmp_path),
        ],
        text=True,
        capture_output=True,
        check=False,
        env={},
    )

    assert result.returncode == 2
    assert "OPENAI_API_KEY is required" in result.stdout
