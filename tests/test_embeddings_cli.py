import subprocess
import sys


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
