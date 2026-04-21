import subprocess
import sys
import json

from lrz_docs.corpus_io import read_jsonl
from crawl_lrz_docs import crawl


def test_crawler_rejects_unknown_source_group():
    result = subprocess.run(
        [
            sys.executable,
            "skills/lrz-linux-cluster/scripts/crawl_lrz_docs.py",
            "--source-group",
            "unknown",
            "--manifest",
            "skills/lrz-linux-cluster/corpus/manifest.example.json",
        ],
        text=True,
        capture_output=True,
        check=False,
    )
    assert result.returncode == 2
    assert "Unknown source group" in result.stderr


def test_crawler_records_parent_and_respects_allowed_prefixes(tmp_path, monkeypatch):
    manifest = {
        "schema_version": 1,
        "source_groups": {
            "linux-cluster": {
                "root_url": "https://doku.lrz.de/linux-root.html",
                "seed_urls": [],
                "allowed_url_prefixes": ["https://doku.lrz.de/linux-"],
                "description": "Fixture docs",
            }
        },
        "embedding": {"provider": "openai", "model": "text-embedding-3-small"},
    }
    manifest_path = tmp_path / "manifest.example.json"
    manifest_path.write_text(json.dumps(manifest), encoding="utf-8")
    pages = {
        "https://doku.lrz.de/linux-root.html": """
            <html><body>
              <h1>Root</h1>
              <a href="https://doku.lrz.de/linux-child.html">Child</a>
              <a href="https://doku.lrz.de/other-doc.html">Other</a>
            </body></html>
        """,
        "https://doku.lrz.de/linux-child.html": "<html><body><h1>Child</h1><p>2FA login</p></body></html>",
    }
    monkeypatch.setattr("crawl_lrz_docs.fetch_text", lambda url: pages[url])

    result = crawl("linux-cluster", manifest_path, tmp_path / "corpus", max_pages=None)

    assert result == 0
    records = read_jsonl(tmp_path / "corpus" / "pages.jsonl")
    assert [record["url"] for record in records] == [
        "https://doku.lrz.de/linux-root.html",
        "https://doku.lrz.de/linux-child.html",
    ]
    assert records[1]["parent_url"] == "https://doku.lrz.de/linux-root.html"
    run_manifest = json.loads((tmp_path / "corpus" / "manifest.json").read_text(encoding="utf-8"))
    assert run_manifest["seed_urls"] == []
    assert run_manifest["allowed_url_prefixes"] == ["https://doku.lrz.de/linux-"]
    assert run_manifest["description"] == "Fixture docs"
