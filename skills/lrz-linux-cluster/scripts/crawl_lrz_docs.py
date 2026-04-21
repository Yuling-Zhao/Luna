#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
import sys
from datetime import datetime, timezone
from pathlib import Path
from urllib.request import Request, urlopen

from lrz_docs.chunking import chunk_page
from lrz_docs.corpus_io import write_jsonl
from lrz_docs.html_extract import extract_page
from lrz_docs.urls import is_lrz_doc_url


def fetch_text(url: str) -> str:
    request = Request(url, headers={"User-Agent": "lrz-linux-cluster-skill/0.1"})
    with urlopen(request, timeout=30) as response:
        return response.read().decode("utf-8", errors="replace")


def utc_now() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")


def load_manifest(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def is_allowed_url(url: str, allowed_prefixes: list[str]) -> bool:
    return is_lrz_doc_url(url) and any(url.startswith(prefix) for prefix in allowed_prefixes)


def crawl(source_group: str, manifest_path: Path, corpus_dir: Path, max_pages: int | None) -> int:
    manifest = load_manifest(manifest_path)
    groups = manifest["source_groups"]
    if source_group not in groups:
        print(f"Unknown source group: {source_group}", file=sys.stderr)
        return 2

    group = groups[source_group]
    allowed_prefixes = group.get("allowed_url_prefixes", ["https://doku.lrz.de/"])
    queue = [(group["root_url"], None), *((url, None) for url in group.get("seed_urls", []))]
    seen: set[str] = set()
    pages = []
    failures = []

    while queue and (max_pages is None or len(pages) < max_pages):
        url, parent_url = queue.pop(0)
        if url in seen or not is_allowed_url(url, allowed_prefixes):
            continue
        seen.add(url)
        try:
            html = fetch_text(url)
            page = extract_page(html, url, source_group, parent_url, utc_now())
            pages.append(page)
            for link in page.outgoing_links:
                queued_urls = {queued_url for queued_url, _ in queue}
                if is_allowed_url(link, allowed_prefixes) and link not in seen and link not in queued_urls:
                    queue.append((link, url))
        except Exception as exc:
            failures.append({"url": url, "error": str(exc)})

    chunks = []
    for page in pages:
        chunks.extend(chunk_page(page))

    corpus_dir.mkdir(parents=True, exist_ok=True)
    write_jsonl(corpus_dir / "pages.jsonl", [page.to_json() for page in pages])
    write_jsonl(corpus_dir / "chunks.jsonl", [chunk.to_json() for chunk in chunks])
    run_manifest = {
        "schema_version": manifest["schema_version"],
        "source_group": source_group,
        "root_url": group["root_url"],
        "seed_urls": group.get("seed_urls", []),
        "allowed_url_prefixes": allowed_prefixes,
        "description": group.get("description", ""),
        "fetched_at": utc_now(),
        "page_count": len(pages),
        "chunk_count": len(chunks),
        "failures": failures,
        "embedding": manifest["embedding"],
    }
    (corpus_dir / "manifest.json").write_text(json.dumps(run_manifest, indent=2, sort_keys=True), encoding="utf-8")
    if failures:
        return 1
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description="Crawl LRZ documentation into a local JSONL corpus.")
    parser.add_argument("--source-group", default="linux-cluster")
    parser.add_argument("--manifest", type=Path, default=Path(__file__).resolve().parents[1] / "corpus" / "manifest.example.json")
    parser.add_argument("--corpus-dir", type=Path, default=Path(__file__).resolve().parents[1] / "corpus")
    parser.add_argument("--max-pages", type=int)
    args = parser.parse_args()
    return crawl(args.source_group, args.manifest, args.corpus_dir, args.max_pages)


if __name__ == "__main__":
    raise SystemExit(main())
