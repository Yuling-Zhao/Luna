import json
import subprocess
import sys


def test_search_reports_missing_corpus(tmp_path):
    result = subprocess.run(
        [
            sys.executable,
            "skills/lrz-linux-cluster/scripts/search_lrz_docs.py",
            "2FA",
            "--corpus-dir",
            str(tmp_path),
        ],
        text=True,
        capture_output=True,
        check=False,
    )
    assert result.returncode == 2
    assert "Missing corpus chunks" in result.stdout


def test_search_falls_back_to_keyword_without_embeddings(tmp_path):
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
    )
    assert result.returncode == 0
    assert "falling back to keyword" in result.stderr
    parsed = json.loads(result.stdout)
    assert parsed[0]["title"] == "Access"
