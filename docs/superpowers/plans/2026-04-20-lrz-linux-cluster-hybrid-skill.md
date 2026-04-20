# LRZ Linux Cluster Hybrid Skill Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Build a GitHub-ready Codex skill repository that answers LRZ Linux Cluster questions using curated references plus local hybrid retrieval over crawled LRZ documentation.

**Architecture:** The installable skill lives in `skills/lrz-linux-cluster`. Python scripts under `skills/lrz-linux-cluster/scripts` crawl LRZ documentation into local JSONL corpus files, build OpenAI document embedding vectors, and search local chunks with keyword, semantic, or hybrid ranking. Keyword search is fully local; semantic and hybrid search embed the query with OpenAI before comparing it with local vectors. Generated corpus files are ignored by git; committed files include the skill, references, scripts, tests, README, and source metadata.

**Tech Stack:** Python 3 standard library for crawling, parsing, JSONL IO, keyword search, vector math, and CLI behavior; OpenAI Embeddings API via `urllib.request`; pytest for tests; Codex skill format with `SKILL.md` and `agents/openai.yaml`.

---

## File Structure

- Create `.gitignore`: ignore generated corpus, Python caches, virtualenvs, coverage, and local env files.
- Create `README.md`: explain purpose, install, crawl, embedding build, search, tests, and GitHub workflow.
- Create `docs/sources.md`: list LRZ roots, crawl policy, live-status caveat, and OpenAI embedding docs.
- Create `pyproject.toml`: pytest config and package metadata for local testing.
- Create `skills/lrz-linux-cluster/SKILL.md`: trigger behavior and operational rules for LRZ answers.
- Create `skills/lrz-linux-cluster/agents/openai.yaml`: UI metadata for the skill.
- Create `skills/lrz-linux-cluster/references/*.md`: curated compact workflow notes.
- Create `skills/lrz-linux-cluster/corpus/manifest.example.json`: versioned source group template.
- Create `skills/lrz-linux-cluster/scripts/crawl_lrz_docs.py`: CLI wrapper for crawling.
- Create `skills/lrz-linux-cluster/scripts/build_embeddings.py`: CLI wrapper for embedding generation.
- Create `skills/lrz-linux-cluster/scripts/search_lrz_docs.py`: CLI wrapper for retrieval.
- Create `skills/lrz-linux-cluster/scripts/lrz_docs/__init__.py`: helper package marker.
- Create `skills/lrz-linux-cluster/scripts/lrz_docs/models.py`: dataclass definitions and JSON helpers.
- Create `skills/lrz-linux-cluster/scripts/lrz_docs/urls.py`: LRZ URL normalization and scope checks.
- Create `skills/lrz-linux-cluster/scripts/lrz_docs/html_extract.py`: HTML title/text/link extraction.
- Create `skills/lrz-linux-cluster/scripts/lrz_docs/chunking.py`: deterministic page chunking.
- Create `skills/lrz-linux-cluster/scripts/lrz_docs/corpus_io.py`: JSONL read/write helpers and corpus paths.
- Create `skills/lrz-linux-cluster/scripts/lrz_docs/keyword.py`: keyword scoring.
- Create `skills/lrz-linux-cluster/scripts/lrz_docs/vectors.py`: cosine similarity and vector IO.
- Create `skills/lrz-linux-cluster/scripts/lrz_docs/openai_embed.py`: OpenAI embeddings client.
- Create `skills/lrz-linux-cluster/scripts/lrz_docs/search.py`: keyword, semantic, and hybrid retrieval.
- Create `tests/fixtures/linux_cluster_root.html`: small LRZ-like root page fixture.
- Create `tests/fixtures/access_login.html`: small LRZ-like article fixture.
- Create `tests/test_urls.py`: URL scope tests.
- Create `tests/test_html_extract.py`: extraction tests.
- Create `tests/test_chunking.py`: chunking tests.
- Create `tests/test_keyword.py`: keyword ranking tests.
- Create `tests/test_vectors.py`: vector similarity tests.
- Create `tests/test_search.py`: hybrid search tests.
- Create `tests/test_cli.py`: CLI failure-path tests.

## Task 1: Repository Scaffold And Versioning Rules

**Files:**
- Create: `.gitignore`
- Create: `README.md`
- Create: `docs/sources.md`
- Create: `pyproject.toml`
- Create: `skills/lrz-linux-cluster/corpus/manifest.example.json`

- [ ] **Step 1: Write scaffold files**

Create `.gitignore`:

```gitignore
__pycache__/
*.py[cod]
.pytest_cache/
.coverage
htmlcov/
.venv/
venv/
.env

skills/lrz-linux-cluster/corpus/manifest.json
skills/lrz-linux-cluster/corpus/pages.jsonl
skills/lrz-linux-cluster/corpus/chunks.jsonl
skills/lrz-linux-cluster/corpus/raw/
skills/lrz-linux-cluster/corpus/embeddings/
```

Create `pyproject.toml`:

```toml
[project]
name = "lrz-linux-cluster-skill"
version = "0.1.0"
description = "Codex skill and local hybrid retrieval tools for LRZ Linux Cluster documentation"
requires-python = ">=3.10"

[tool.pytest.ini_options]
testpaths = ["tests"]
pythonpath = ["skills/lrz-linux-cluster/scripts"]
```

Create `skills/lrz-linux-cluster/corpus/manifest.example.json`:

```json
{
  "schema_version": 1,
  "source_groups": {
    "linux-cluster": {
      "root_url": "https://doku.lrz.de/linux-cluster-10745672.html",
      "seed_urls": [
        "https://doku.lrz.de/access-and-login-to-the-linux-cluster-10745974.html"
      ],
      "allowed_url_prefixes": [
        "https://doku.lrz.de/"
      ],
      "description": "LRZ Linux Cluster documentation tree"
    }
  },
  "default_source_group": "linux-cluster",
  "embedding": {
    "provider": "openai",
    "model": "text-embedding-3-small"
  }
}
```

Create `README.md` with these exact sections:

```markdown
# LRZ Linux Cluster Codex Skill

This repository contains a Codex skill and local retrieval tools for answering LRZ Linux Cluster usage questions from a local documentation snapshot.

## Layout

- `skills/lrz-linux-cluster/`: installable Codex skill
- `skills/lrz-linux-cluster/references/`: curated LRZ workflow notes
- `skills/lrz-linux-cluster/scripts/`: crawler, embedding builder, and search CLI
- `skills/lrz-linux-cluster/corpus/`: generated local documentation snapshot and indexes
- `tests/`: offline unit tests

## Refresh Documentation

```bash
python3 skills/lrz-linux-cluster/scripts/crawl_lrz_docs.py --source-group linux-cluster
```

## Build OpenAI Embeddings

```bash
OPENAI_API_KEY=... python3 skills/lrz-linux-cluster/scripts/build_embeddings.py --source-group linux-cluster
```

OpenAI is called while building document embeddings. Keyword search uses local files only; semantic and hybrid search also call OpenAI to embed the query.

## Search

```bash
python3 skills/lrz-linux-cluster/scripts/search_lrz_docs.py "2FA recovery token"
OPENAI_API_KEY=... python3 skills/lrz-linux-cluster/scripts/search_lrz_docs.py "where should I put temporary output" --mode hybrid
```

## Test

```bash
python3 -m pytest
```

## Install As A Codex Skill

Copy or symlink `skills/lrz-linux-cluster` into `~/.codex/skills/lrz-linux-cluster`.

## Live LRZ State

Cluster status, maintenance windows, queue load, and current installed software versions must be checked against live LRZ status or documentation.
```

Create `docs/sources.md`:

```markdown
# Sources

## LRZ Linux Cluster

- Root: https://doku.lrz.de/linux-cluster-10745672.html
- Initial seed: https://doku.lrz.de/access-and-login-to-the-linux-cluster-10745974.html

The crawler follows in-scope LRZ documentation pages under `https://doku.lrz.de/` that belong to the Linux Cluster tree. External service links are retained as page references but are not crawled.

## OpenAI Embeddings

- Embeddings guide: https://platform.openai.com/docs/guides/embeddings
- Model: `text-embedding-3-small`

Document embeddings are generated explicitly by `build_embeddings.py`. Keyword search over the local corpus does not call OpenAI. Semantic and hybrid search embed the query with OpenAI before comparing it to local document vectors.

## Live State

Current LRZ status, maintenance, queue load, and changing software versions require live verification.
```

- [ ] **Step 2: Verify scaffold files exist**

Run: `test -f README.md && test -f pyproject.toml && test -f skills/lrz-linux-cluster/corpus/manifest.example.json`

Expected: exit code 0.

- [ ] **Step 3: Commit scaffold**

```bash
git add .gitignore README.md docs/sources.md pyproject.toml skills/lrz-linux-cluster/corpus/manifest.example.json
git commit -m "chore: scaffold LRZ skill repository"
```

## Task 2: Corpus Models And IO Helpers

**Files:**
- Create: `skills/lrz-linux-cluster/scripts/lrz_docs/__init__.py`
- Create: `skills/lrz-linux-cluster/scripts/lrz_docs/models.py`
- Create: `skills/lrz-linux-cluster/scripts/lrz_docs/corpus_io.py`
- Test: `tests/test_models_io.py`

- [ ] **Step 1: Write failing tests**

Create `tests/test_models_io.py`:

```python
from pathlib import Path

from lrz_docs.corpus_io import read_jsonl, write_jsonl
from lrz_docs.models import ChunkRecord, PageRecord


def test_page_record_round_trip(tmp_path: Path):
    page = PageRecord(
        page_id="linux-cluster-10745672",
        source_group="linux-cluster",
        title="Linux Cluster",
        url="https://doku.lrz.de/linux-cluster-10745672.html",
        parent_url=None,
        headings=["Subpages"],
        text="CoolMUC cluster documentation",
        outgoing_links=["https://doku.lrz.de/access-and-login-to-the-linux-cluster-10745974.html"],
        fetched_at="2026-04-20T12:00:00Z",
    )
    path = tmp_path / "pages.jsonl"
    write_jsonl(path, [page.to_json()])
    assert read_jsonl(path) == [page.to_json()]


def test_chunk_record_has_stable_fields():
    chunk = ChunkRecord(
        chunk_id="linux-cluster-10745672#0001",
        page_id="linux-cluster-10745672",
        source_group="linux-cluster",
        title="Linux Cluster",
        url="https://doku.lrz.de/linux-cluster-10745672.html",
        heading_path=["Subpages"],
        text="Login and Slurm job documentation",
        char_start=0,
        char_end=33,
    )
    assert chunk.to_json()["chunk_id"] == "linux-cluster-10745672#0001"
    assert chunk.to_json()["heading_path"] == ["Subpages"]
```

- [ ] **Step 2: Run tests to verify failure**

Run: `python3 -m pytest tests/test_models_io.py -v`

Expected: FAIL with `ModuleNotFoundError: No module named 'lrz_docs'`.

- [ ] **Step 3: Implement models and IO**

Create `skills/lrz-linux-cluster/scripts/lrz_docs/__init__.py`:

```python
"""Helpers for LRZ documentation corpus, embeddings, and search."""
```

Create `skills/lrz-linux-cluster/scripts/lrz_docs/models.py`:

```python
from __future__ import annotations

from dataclasses import asdict, dataclass
from typing import Any


@dataclass(frozen=True)
class PageRecord:
    page_id: str
    source_group: str
    title: str
    url: str
    parent_url: str | None
    headings: list[str]
    text: str
    outgoing_links: list[str]
    fetched_at: str

    def to_json(self) -> dict[str, Any]:
        return asdict(self)


@dataclass(frozen=True)
class ChunkRecord:
    chunk_id: str
    page_id: str
    source_group: str
    title: str
    url: str
    heading_path: list[str]
    text: str
    char_start: int
    char_end: int

    def to_json(self) -> dict[str, Any]:
        return asdict(self)
```

Create `skills/lrz-linux-cluster/scripts/lrz_docs/corpus_io.py`:

```python
from __future__ import annotations

import json
from pathlib import Path
from typing import Iterable


def repo_root_from_script(script_path: Path) -> Path:
    return script_path.resolve().parents[3]


def skill_root_from_script(script_path: Path) -> Path:
    return script_path.resolve().parents[1]


def read_jsonl(path: Path) -> list[dict]:
    if not path.exists():
        return []
    records: list[dict] = []
    with path.open("r", encoding="utf-8") as handle:
        for line in handle:
            stripped = line.strip()
            if stripped:
                records.append(json.loads(stripped))
    return records


def write_jsonl(path: Path, records: Iterable[dict]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8") as handle:
        for record in records:
            handle.write(json.dumps(record, ensure_ascii=False, sort_keys=True))
            handle.write("\n")
```

- [ ] **Step 4: Run tests to verify pass**

Run: `python3 -m pytest tests/test_models_io.py -v`

Expected: PASS.

- [ ] **Step 5: Commit models and IO**

```bash
git add tests/test_models_io.py skills/lrz-linux-cluster/scripts/lrz_docs
git commit -m "feat: add LRZ corpus models and IO"
```

## Task 3: URL Filtering And HTML Extraction

**Files:**
- Create: `skills/lrz-linux-cluster/scripts/lrz_docs/urls.py`
- Create: `skills/lrz-linux-cluster/scripts/lrz_docs/html_extract.py`
- Create: `tests/fixtures/linux_cluster_root.html`
- Create: `tests/fixtures/access_login.html`
- Test: `tests/test_urls.py`
- Test: `tests/test_html_extract.py`

- [ ] **Step 1: Write failing tests and fixtures**

Create `tests/fixtures/linux_cluster_root.html`:

```html
<html>
  <head><title>Linux Cluster - LRZ Dokumentationsplattform</title></head>
  <body>
    <h1>Linux Cluster</h1>
    <h1>Subpages</h1>
    <h4><a href="/access-and-login-to-the-linux-cluster-10745974.html">Access and Login to the Linux-Cluster</a></h4>
    <a href="https://servicedesk.lrz.de/">Service Desk</a>
    <p>The LRZ CoolMUC cluster serves as a general purpose high-performance system.</p>
  </body>
</html>
```

Create `tests/fixtures/access_login.html`:

```html
<html>
  <head><title>Access and Login to the Linux-Cluster</title></head>
  <body>
    <h1>Access and Login to the Linux-Cluster</h1>
    <p>2FA is mandatory for access to the Linux Cluster.</p>
    <pre>ssh -Y xxyyyzz@cool.hpc.lrz.de</pre>
  </body>
</html>
```

Create `tests/test_urls.py`:

```python
from lrz_docs.urls import is_external_link, is_lrz_doc_url, normalize_url, page_id_from_url


def test_normalize_relative_lrz_url():
    base = "https://doku.lrz.de/linux-cluster-10745672.html"
    assert normalize_url("/access-and-login-to-the-linux-cluster-10745974.html", base) == (
        "https://doku.lrz.de/access-and-login-to-the-linux-cluster-10745974.html"
    )


def test_lrz_doc_scope_and_external_links():
    assert is_lrz_doc_url("https://doku.lrz.de/linux-cluster-10745672.html")
    assert not is_lrz_doc_url("https://servicedesk.lrz.de/")
    assert is_external_link("https://servicedesk.lrz.de/")
    assert not is_external_link("https://doku.lrz.de/linux-cluster-10745672.html")


def test_page_id_from_url():
    assert page_id_from_url("https://doku.lrz.de/linux-cluster-10745672.html") == "linux-cluster-10745672"
```

Create `tests/test_html_extract.py`:

```python
from pathlib import Path

from lrz_docs.html_extract import extract_page


def test_extract_page_title_text_headings_and_links():
    html = Path("tests/fixtures/linux_cluster_root.html").read_text(encoding="utf-8")
    page = extract_page(
        html=html,
        url="https://doku.lrz.de/linux-cluster-10745672.html",
        source_group="linux-cluster",
        parent_url=None,
        fetched_at="2026-04-20T12:00:00Z",
    )
    assert page.title == "Linux Cluster"
    assert "CoolMUC cluster" in page.text
    assert "Subpages" in page.headings
    assert "https://doku.lrz.de/access-and-login-to-the-linux-cluster-10745974.html" in page.outgoing_links
    assert "https://servicedesk.lrz.de/" in page.outgoing_links
```

- [ ] **Step 2: Run tests to verify failure**

Run: `python3 -m pytest tests/test_urls.py tests/test_html_extract.py -v`

Expected: FAIL with missing modules.

- [ ] **Step 3: Implement URL and HTML helpers**

Create `skills/lrz-linux-cluster/scripts/lrz_docs/urls.py`:

```python
from __future__ import annotations

from urllib.parse import urljoin, urlparse


LRZ_DOC_HOST = "doku.lrz.de"


def normalize_url(href: str, base_url: str) -> str:
    return urljoin(base_url, href).split("#", 1)[0]


def is_lrz_doc_url(url: str) -> bool:
    parsed = urlparse(url)
    return parsed.scheme in {"http", "https"} and parsed.netloc == LRZ_DOC_HOST and parsed.path.endswith(".html")


def is_external_link(url: str) -> bool:
    parsed = urlparse(url)
    return bool(parsed.netloc) and parsed.netloc != LRZ_DOC_HOST


def page_id_from_url(url: str) -> str:
    name = urlparse(url).path.rsplit("/", 1)[-1]
    return name.removesuffix(".html")
```

Create `skills/lrz-linux-cluster/scripts/lrz_docs/html_extract.py`:

```python
from __future__ import annotations

from html.parser import HTMLParser

from .models import PageRecord
from .urls import normalize_url, page_id_from_url


class LRZHTMLParser(HTMLParser):
    def __init__(self, base_url: str) -> None:
        super().__init__()
        self.base_url = base_url
        self.title_parts: list[str] = []
        self.text_parts: list[str] = []
        self.headings: list[str] = []
        self.links: list[str] = []
        self._capture_title = False
        self._heading_tag: str | None = None
        self._heading_parts: list[str] = []
        self._skip_depth = 0

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        if tag in {"script", "style", "noscript"}:
            self._skip_depth += 1
            return
        if tag == "title":
            self._capture_title = True
        if tag in {"h1", "h2", "h3", "h4", "h5", "h6"}:
            self._heading_tag = tag
            self._heading_parts = []
        if tag == "a":
            for key, value in attrs:
                if key == "href" and value:
                    self.links.append(normalize_url(value, self.base_url))

    def handle_endtag(self, tag: str) -> None:
        if tag in {"script", "style", "noscript"} and self._skip_depth:
            self._skip_depth -= 1
            return
        if tag == "title":
            self._capture_title = False
        if self._heading_tag == tag:
            heading = " ".join("".join(self._heading_parts).split())
            if heading:
                self.headings.append(heading)
            self._heading_tag = None
            self._heading_parts = []

    def handle_data(self, data: str) -> None:
        if self._skip_depth:
            return
        clean = " ".join(data.split())
        if not clean:
            return
        if self._capture_title:
            self.title_parts.append(clean)
        if self._heading_tag:
            self._heading_parts.append(clean)
        self.text_parts.append(clean)


def extract_page(
    html: str,
    url: str,
    source_group: str,
    parent_url: str | None,
    fetched_at: str,
) -> PageRecord:
    parser = LRZHTMLParser(url)
    parser.feed(html)
    raw_title = " ".join(parser.title_parts) or (parser.headings[0] if parser.headings else url)
    title = raw_title.replace(" - LRZ Dokumentationsplattform", "").strip()
    return PageRecord(
        page_id=page_id_from_url(url),
        source_group=source_group,
        title=title,
        url=url,
        parent_url=parent_url,
        headings=parser.headings,
        text="\n".join(parser.text_parts),
        outgoing_links=sorted(set(parser.links)),
        fetched_at=fetched_at,
    )
```

- [ ] **Step 4: Run tests to verify pass**

Run: `python3 -m pytest tests/test_urls.py tests/test_html_extract.py -v`

Expected: PASS.

- [ ] **Step 5: Commit URL and extraction helpers**

```bash
git add tests/fixtures tests/test_urls.py tests/test_html_extract.py skills/lrz-linux-cluster/scripts/lrz_docs/urls.py skills/lrz-linux-cluster/scripts/lrz_docs/html_extract.py
git commit -m "feat: extract LRZ documentation pages"
```

## Task 4: Chunking

**Files:**
- Create: `skills/lrz-linux-cluster/scripts/lrz_docs/chunking.py`
- Test: `tests/test_chunking.py`

- [ ] **Step 1: Write failing tests**

Create `tests/test_chunking.py`:

```python
from lrz_docs.chunking import chunk_page
from lrz_docs.models import PageRecord


def test_chunk_page_creates_stable_chunk_ids():
    page = PageRecord(
        page_id="access-and-login-to-the-linux-cluster-10745974",
        source_group="linux-cluster",
        title="Access and Login",
        url="https://doku.lrz.de/access-and-login-to-the-linux-cluster-10745974.html",
        parent_url=None,
        headings=["Security and Login"],
        text="2FA is mandatory. Use ssh to login. " * 20,
        outgoing_links=[],
        fetched_at="2026-04-20T12:00:00Z",
    )
    chunks = chunk_page(page, max_chars=120, overlap_chars=20)
    assert chunks[0].chunk_id == "access-and-login-to-the-linux-cluster-10745974#0001"
    assert chunks[0].heading_path == ["Security and Login"]
    assert len(chunks) > 1
    assert chunks[1].char_start < chunks[0].char_end
```

- [ ] **Step 2: Run test to verify failure**

Run: `python3 -m pytest tests/test_chunking.py -v`

Expected: FAIL with missing module.

- [ ] **Step 3: Implement chunking**

Create `skills/lrz-linux-cluster/scripts/lrz_docs/chunking.py`:

```python
from __future__ import annotations

from .models import ChunkRecord, PageRecord


def chunk_page(page: PageRecord, max_chars: int = 1800, overlap_chars: int = 200) -> list[ChunkRecord]:
    text = "\n".join(line.strip() for line in page.text.splitlines() if line.strip())
    if not text:
        return []
    if overlap_chars >= max_chars:
        raise ValueError("overlap_chars must be smaller than max_chars")

    chunks: list[ChunkRecord] = []
    start = 0
    index = 1
    while start < len(text):
        end = min(len(text), start + max_chars)
        if end < len(text):
            split_at = text.rfind(" ", start, end)
            if split_at > start + max_chars // 2:
                end = split_at
        chunk_text = text[start:end].strip()
        if chunk_text:
            chunks.append(
                ChunkRecord(
                    chunk_id=f"{page.page_id}#{index:04d}",
                    page_id=page.page_id,
                    source_group=page.source_group,
                    title=page.title,
                    url=page.url,
                    heading_path=page.headings[:3],
                    text=chunk_text,
                    char_start=start,
                    char_end=end,
                )
            )
            index += 1
        if end >= len(text):
            break
        start = max(0, end - overlap_chars)
    return chunks
```

- [ ] **Step 4: Run test to verify pass**

Run: `python3 -m pytest tests/test_chunking.py -v`

Expected: PASS.

- [ ] **Step 5: Commit chunking**

```bash
git add tests/test_chunking.py skills/lrz-linux-cluster/scripts/lrz_docs/chunking.py
git commit -m "feat: chunk LRZ pages for retrieval"
```

## Task 5: Crawler CLI

**Files:**
- Create: `skills/lrz-linux-cluster/scripts/crawl_lrz_docs.py`
- Test: `tests/test_crawler_cli.py`

- [ ] **Step 1: Write failing CLI tests**

Create `tests/test_crawler_cli.py`:

```python
import subprocess
import sys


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
```

- [ ] **Step 2: Run test to verify failure**

Run: `python3 -m pytest tests/test_crawler_cli.py -v`

Expected: FAIL because `crawl_lrz_docs.py` does not exist.

- [ ] **Step 3: Implement crawler CLI**

Create `skills/lrz-linux-cluster/scripts/crawl_lrz_docs.py`:

```python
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


def crawl(source_group: str, manifest_path: Path, corpus_dir: Path, max_pages: int | None) -> int:
    manifest = load_manifest(manifest_path)
    groups = manifest["source_groups"]
    if source_group not in groups:
        print(f"Unknown source group: {source_group}", file=sys.stderr)
        return 2

    group = groups[source_group]
    queue = [group["root_url"], *group.get("seed_urls", [])]
    seen: set[str] = set()
    pages = []
    failures = []

    while queue and (max_pages is None or len(pages) < max_pages):
        url = queue.pop(0)
        if url in seen or not is_lrz_doc_url(url):
            continue
        seen.add(url)
        try:
            html = fetch_text(url)
            page = extract_page(html, url, source_group, None, utc_now())
            pages.append(page)
            for link in page.outgoing_links:
                if is_lrz_doc_url(link) and link not in seen and link not in queue:
                    queue.append(link)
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
```

- [ ] **Step 4: Run tests**

Run: `python3 -m pytest tests/test_crawler_cli.py -v`

Expected: PASS.

- [ ] **Step 5: Commit crawler**

```bash
git add tests/test_crawler_cli.py skills/lrz-linux-cluster/scripts/crawl_lrz_docs.py
git commit -m "feat: add LRZ documentation crawler"
```

## Task 6: Keyword, Vector, And Hybrid Search

**Files:**
- Create: `skills/lrz-linux-cluster/scripts/lrz_docs/keyword.py`
- Create: `skills/lrz-linux-cluster/scripts/lrz_docs/vectors.py`
- Create: `skills/lrz-linux-cluster/scripts/lrz_docs/openai_embed.py`
- Create: `skills/lrz-linux-cluster/scripts/lrz_docs/search.py`
- Create: `skills/lrz-linux-cluster/scripts/search_lrz_docs.py`
- Test: `tests/test_keyword.py`
- Test: `tests/test_vectors.py`
- Test: `tests/test_search.py`

- [ ] **Step 1: Write failing tests**

Create `tests/test_keyword.py`:

```python
from lrz_docs.keyword import keyword_score


def test_keyword_score_rewards_exact_terms():
    assert keyword_score("2FA recovery token", "Use a TAN list as a recovery token for 2FA.") > 0
    assert keyword_score("SCRATCH_DSS", "Use SCRATCH_DSS for temporary output.") > keyword_score("SCRATCH_DSS", "Use HOME.")
```

Create `tests/test_vectors.py`:

```python
from lrz_docs.vectors import cosine_similarity


def test_cosine_similarity():
    assert cosine_similarity([1.0, 0.0], [1.0, 0.0]) == 1.0
    assert cosine_similarity([1.0, 0.0], [0.0, 1.0]) == 0.0
```

Create `tests/test_search.py`:

```python
from lrz_docs.search import search_chunks


def test_hybrid_search_combines_keyword_and_semantic():
    chunks = [
        {
            "chunk_id": "a#0001",
            "title": "Access",
            "url": "https://doku.lrz.de/access.html",
            "heading_path": ["Login"],
            "text": "2FA recovery token via TAN list",
        },
        {
            "chunk_id": "b#0001",
            "title": "Jobs",
            "url": "https://doku.lrz.de/jobs.html",
            "heading_path": ["Slurm"],
            "text": "Submit serial jobs with sbatch",
        },
    ]
    vectors = {"a#0001": [1.0, 0.0], "b#0001": [0.0, 1.0]}
    results = search_chunks("2FA recovery", chunks, query_vector=[1.0, 0.0], vectors=vectors, mode="hybrid")
    assert results[0]["chunk_id"] == "a#0001"
    assert results[0]["keyword_score"] > 0
    assert results[0]["semantic_score"] == 1.0
```

- [ ] **Step 2: Run tests to verify failure**

Run: `python3 -m pytest tests/test_keyword.py tests/test_vectors.py tests/test_search.py -v`

Expected: FAIL with missing modules.

- [ ] **Step 3: Implement retrieval helpers**

Create `skills/lrz-linux-cluster/scripts/lrz_docs/keyword.py`:

```python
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
    for term in terms:
        score += counts.get(term, 0)
        if term in text.lower():
            score += 0.5
    return score / len(terms)
```

Create `skills/lrz-linux-cluster/scripts/lrz_docs/vectors.py`:

```python
from __future__ import annotations

import math

from .corpus_io import read_jsonl


def cosine_similarity(left: list[float], right: list[float]) -> float:
    if len(left) != len(right) or not left:
        return 0.0
    dot = sum(a * b for a, b in zip(left, right))
    left_norm = math.sqrt(sum(a * a for a in left))
    right_norm = math.sqrt(sum(b * b for b in right))
    if left_norm == 0.0 or right_norm == 0.0:
        return 0.0
    return round(dot / (left_norm * right_norm), 10)


def load_vectors(path) -> dict[str, list[float]]:
    return {record["chunk_id"]: record["embedding"] for record in read_jsonl(path)}
```

Create `skills/lrz-linux-cluster/scripts/lrz_docs/search.py`:

```python
from __future__ import annotations

from .keyword import keyword_score
from .vectors import cosine_similarity


def normalize_scores(values: list[float]) -> list[float]:
    if not values:
        return []
    high = max(values)
    if high <= 0:
        return [0.0 for _ in values]
    return [value / high for value in values]


def search_chunks(
    query: str,
    chunks: list[dict],
    query_vector: list[float] | None = None,
    vectors: dict[str, list[float]] | None = None,
    mode: str = "hybrid",
    limit: int = 5,
) -> list[dict]:
    if mode not in {"keyword", "semantic", "hybrid"}:
        raise ValueError("mode must be keyword, semantic, or hybrid")
    vectors = vectors or {}
    keyword_scores = [keyword_score(query, chunk.get("text", "")) for chunk in chunks]
    semantic_scores = [
        cosine_similarity(query_vector, vectors.get(chunk.get("chunk_id"), [])) if query_vector else 0.0
        for chunk in chunks
    ]
    keyword_norm = normalize_scores(keyword_scores)
    semantic_norm = normalize_scores(semantic_scores)

    results = []
    for index, chunk in enumerate(chunks):
        if mode == "keyword":
            combined = keyword_norm[index]
        elif mode == "semantic":
            combined = semantic_norm[index]
        else:
            combined = (0.45 * keyword_norm[index]) + (0.55 * semantic_norm[index])
        if combined <= 0:
            continue
        result = dict(chunk)
        result["keyword_score"] = keyword_scores[index]
        result["semantic_score"] = semantic_scores[index]
        result["score"] = combined
        result["snippet"] = chunk.get("text", "")[:320]
        results.append(result)
    return sorted(results, key=lambda item: item["score"], reverse=True)[:limit]
```

Create `skills/lrz-linux-cluster/scripts/lrz_docs/openai_embed.py` with a reusable `embed_texts(api_key, texts, model)` helper. The helper posts to `https://api.openai.com/v1/embeddings` and returns embeddings sorted by response index. Task 7 reuses this helper for document vectors.

Create `skills/lrz-linux-cluster/scripts/search_lrz_docs.py`:

```python
#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
from pathlib import Path

from lrz_docs.corpus_io import read_jsonl
from lrz_docs.openai_embed import embed_texts
from lrz_docs.search import search_chunks
from lrz_docs.vectors import load_vectors


def main() -> int:
    parser = argparse.ArgumentParser(description="Search the local LRZ documentation corpus.")
    parser.add_argument("query")
    parser.add_argument("--mode", choices=["keyword", "semantic", "hybrid"], default="hybrid")
    parser.add_argument("--limit", type=int, default=5)
    parser.add_argument("--model", default="text-embedding-3-small")
    parser.add_argument("--corpus-dir", type=Path, default=Path(__file__).resolve().parents[1] / "corpus")
    args = parser.parse_args()

    chunks_path = args.corpus_dir / "chunks.jsonl"
    if not chunks_path.exists():
        print(f"Missing corpus chunks: {chunks_path}")
        print("Run crawl_lrz_docs.py before searching.")
        return 2

    chunks = read_jsonl(chunks_path)
    vectors = {}
    query_vector = None
    if args.mode in {"semantic", "hybrid"}:
        vectors_path = args.corpus_dir / "embeddings" / f"linux-cluster.openai.{args.model}.vectors.jsonl"
        if vectors_path.exists():
            vectors = load_vectors(vectors_path)
            api_key = os.environ.get("OPENAI_API_KEY")
            if not api_key:
                print("OPENAI_API_KEY is required for semantic or hybrid search with embeddings.")
                return 2
            query_vector = embed_texts(api_key, [args.query], args.model)[0]
        elif args.mode == "semantic":
            print(f"Missing embeddings: {vectors_path}")
            return 2
        else:
            print("Embeddings missing; falling back to keyword search.")
            args.mode = "keyword"

    results = search_chunks(args.query, chunks, query_vector=query_vector, vectors=vectors, mode=args.mode, limit=args.limit)
    print(json.dumps(results, indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
```

- [ ] **Step 4: Run tests to verify pass**

Run: `python3 -m pytest tests/test_keyword.py tests/test_vectors.py tests/test_search.py -v`

Expected: PASS.

- [ ] **Step 5: Commit retrieval**

```bash
git add tests/test_keyword.py tests/test_vectors.py tests/test_search.py skills/lrz-linux-cluster/scripts/lrz_docs/keyword.py skills/lrz-linux-cluster/scripts/lrz_docs/vectors.py skills/lrz-linux-cluster/scripts/lrz_docs/openai_embed.py skills/lrz-linux-cluster/scripts/lrz_docs/search.py skills/lrz-linux-cluster/scripts/search_lrz_docs.py
git commit -m "feat: add local hybrid retrieval"
```

## Task 7: OpenAI Embedding Builder

**Files:**
- Modify: `skills/lrz-linux-cluster/scripts/lrz_docs/openai_embed.py`
- Create: `skills/lrz-linux-cluster/scripts/build_embeddings.py`
- Test: `tests/test_embeddings_cli.py`

- [ ] **Step 1: Write failing tests**

Create `tests/test_embeddings_cli.py`:

```python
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
```

- [ ] **Step 2: Run test to verify failure**

Run: `python3 -m pytest tests/test_embeddings_cli.py -v`

Expected: FAIL because `build_embeddings.py` does not exist.

- [ ] **Step 3: Implement embedding client and CLI**

Confirm `skills/lrz-linux-cluster/scripts/lrz_docs/openai_embed.py` exists from Task 6 with this reusable helper:

```python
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
```

Create `skills/lrz-linux-cluster/scripts/build_embeddings.py`:

```python
#!/usr/bin/env python3
from __future__ import annotations

import argparse
import os
import sys
from pathlib import Path

from lrz_docs.corpus_io import read_jsonl, write_jsonl
from lrz_docs.openai_embed import embed_texts


def batched(records: list[dict], size: int) -> list[list[dict]]:
    return [records[index : index + size] for index in range(0, len(records), size)]


def main() -> int:
    parser = argparse.ArgumentParser(description="Build OpenAI embeddings for local LRZ chunks.")
    parser.add_argument("--source-group", default="linux-cluster")
    parser.add_argument("--model", default="text-embedding-3-small")
    parser.add_argument("--batch-size", type=int, default=64)
    parser.add_argument("--corpus-dir", type=Path, default=Path(__file__).resolve().parents[1] / "corpus")
    args = parser.parse_args()

    api_key = os.environ.get("OPENAI_API_KEY")
    if not api_key:
        print("OPENAI_API_KEY is required to build embeddings.", file=sys.stderr)
        return 2

    chunks_path = args.corpus_dir / "chunks.jsonl"
    if not chunks_path.exists():
        print(f"Missing chunks file: {chunks_path}", file=sys.stderr)
        return 2

    chunks = [chunk for chunk in read_jsonl(chunks_path) if chunk.get("source_group") == args.source_group]
    output_dir = args.corpus_dir / "embeddings"
    output_path = output_dir / f"{args.source_group}.openai.{args.model}.vectors.jsonl"
    metadata_path = output_dir / f"{args.source_group}.openai.{args.model}.metadata.jsonl"

    vector_records = []
    metadata_records = []
    for batch in batched(chunks, args.batch_size):
        embeddings = embed_texts(api_key, [record["text"] for record in batch], args.model)
        for record, embedding in zip(batch, embeddings):
            vector_records.append({"chunk_id": record["chunk_id"], "embedding": embedding})
            metadata_records.append(
                {
                    "chunk_id": record["chunk_id"],
                    "source_group": record["source_group"],
                    "title": record["title"],
                    "url": record["url"],
                    "model": args.model,
                    "provider": "openai",
                }
            )

    write_jsonl(output_path, vector_records)
    write_jsonl(metadata_path, metadata_records)
    print(f"Wrote {len(vector_records)} embeddings to {output_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
```

- [ ] **Step 4: Run test to verify pass**

Run: `python3 -m pytest tests/test_embeddings_cli.py -v`

Expected: PASS.

- [ ] **Step 5: Commit embedding builder**

```bash
git add tests/test_embeddings_cli.py skills/lrz-linux-cluster/scripts/lrz_docs/openai_embed.py skills/lrz-linux-cluster/scripts/build_embeddings.py
git commit -m "feat: build OpenAI embeddings for LRZ chunks"
```

## Task 8: Skill And Curated References

**Files:**
- Create: `skills/lrz-linux-cluster/SKILL.md`
- Create: `skills/lrz-linux-cluster/agents/openai.yaml`
- Create: `skills/lrz-linux-cluster/references/access-login.md`
- Create: `skills/lrz-linux-cluster/references/ssh-2fa.md`
- Create: `skills/lrz-linux-cluster/references/slurm-jobs.md`
- Create: `skills/lrz-linux-cluster/references/filesystems.md`
- Create: `skills/lrz-linux-cluster/references/software-modules.md`
- Create: `skills/lrz-linux-cluster/references/policies.md`
- Create: `skills/lrz-linux-cluster/references/data-transfer.md`
- Create: `skills/lrz-linux-cluster/references/troubleshooting.md`
- Test: `tests/test_skill_files.py`

- [ ] **Step 1: Write failing tests**

Create `tests/test_skill_files.py`:

```python
from pathlib import Path


def test_skill_frontmatter_and_references_exist():
    skill = Path("skills/lrz-linux-cluster/SKILL.md").read_text(encoding="utf-8")
    assert "name: lrz-linux-cluster" in skill
    assert "search_lrz_docs.py" in skill
    for name in [
        "access-login.md",
        "ssh-2fa.md",
        "slurm-jobs.md",
        "filesystems.md",
        "software-modules.md",
        "policies.md",
        "data-transfer.md",
        "troubleshooting.md",
    ]:
        assert Path("skills/lrz-linux-cluster/references", name).exists()
```

- [ ] **Step 2: Run test to verify failure**

Run: `python3 -m pytest tests/test_skill_files.py -v`

Expected: FAIL because skill files do not exist.

- [ ] **Step 3: Create skill files**

Create `skills/lrz-linux-cluster/SKILL.md`:

```markdown
---
name: lrz-linux-cluster
description: Use when answering questions about LRZ Linux Cluster, CoolMUC, LRZ HPC login, SSH, 2FA, Slurm jobs, filesystems, modules, data transfer, policies, or troubleshooting. Uses curated references first and local hybrid retrieval over a generated LRZ documentation corpus when details or citations are needed.
---

# LRZ Linux Cluster Expert

Use this skill for LRZ Linux Cluster operational questions. Prefer concise, source-backed answers with commands only when the local references or corpus support them.

## Answering Workflow

1. Identify the topic: access/login, SSH/2FA, Slurm, filesystems, modules, policy, transfer, troubleshooting, or status.
2. Read the relevant compact reference file from `references/`.
3. For detailed, uncommon, policy-sensitive, or source-sensitive questions, run local search:

```bash
python3 skills/lrz-linux-cluster/scripts/search_lrz_docs.py "<query>" --mode hybrid
```

4. Cite LRZ page titles and URLs from search results when giving operational instructions.
5. If the corpus is missing, say that the local LRZ corpus must be built with `crawl_lrz_docs.py`.
6. If embeddings are missing, use keyword results and state that semantic ranking is unavailable.
7. For current status, maintenance, queue load, or installed software versions, verify live LRZ sources instead of relying on the local snapshot.

## References

- Access and login: `references/access-login.md`
- SSH and 2FA: `references/ssh-2fa.md`
- Slurm jobs: `references/slurm-jobs.md`
- Filesystems: `references/filesystems.md`
- Software modules: `references/software-modules.md`
- Policies: `references/policies.md`
- Data transfer: `references/data-transfer.md`
- Troubleshooting: `references/troubleshooting.md`

## Refresh Commands

```bash
python3 skills/lrz-linux-cluster/scripts/crawl_lrz_docs.py --source-group linux-cluster
OPENAI_API_KEY=... python3 skills/lrz-linux-cluster/scripts/build_embeddings.py --source-group linux-cluster
```

OpenAI is used when document embeddings are built or refreshed and when semantic/hybrid search embeds the query.
```

Create `skills/lrz-linux-cluster/agents/openai.yaml`:

```yaml
display_name: LRZ Linux Cluster
short_description: Answer LRZ Linux Cluster questions with curated guidance and local documentation search.
default_prompt: Use the LRZ Linux Cluster skill to answer with concise source-backed operational guidance.
```

Create `skills/lrz-linux-cluster/references/access-login.md`:

```markdown
# Access And Login

Sources:

- https://doku.lrz.de/access-and-login-to-the-linux-cluster-10745974.html
- https://doku.lrz.de/linux-cluster-10745672.html

Key points:

- Linux Cluster access requires an LRZ account with Linux Cluster permission.
- Login is via SSH to `cool.hpc.lrz.de`.
- Password login uses the default SSH port.
- Public-key authentication uses port `2222`.
- `cool.hpc.lrz.de` is a round-robin address for Linux Cluster login nodes.
- After login, users start in their HOME directory.
```

Create `skills/lrz-linux-cluster/references/ssh-2fa.md`:

```markdown
# SSH And 2FA

Sources:

- https://doku.lrz.de/access-and-login-to-the-linux-cluster-10745974.html
- https://doku.lrz.de/linux-cluster-10745672.html

Use local corpus search for exact 2FA setup steps, SSH fingerprint details, token-specific instructions, or policy-sensitive login behavior.

Key points:

- 2FA is mandatory for Linux Cluster access.
- Configure 2FA before attempting normal cluster login.
- Supported login factors include TOTP, YubiKey, TAN list, and PUSH, with different support levels.
- LRZ recommends multiple tokens so the user is not locked out if a phone or app is lost.
- TOTP users enter the one-time password from the authenticator app when prompted.
- PUSH users press Enter at the 2FA prompt and approve the mobile notification.
- YubiKey users touch the hardware token when prompted.
- Users with multiple LRZ user IDs must configure 2FA separately for each account.
```

Create `skills/lrz-linux-cluster/references/slurm-jobs.md`:

```markdown
# Slurm Jobs

Sources:

- https://doku.lrz.de/linux-cluster-10745672.html

Use local corpus search for partition names, serial versus parallel examples, interactive job syntax, large-memory job guidance, and Slurm command examples.

Key points:

- Computations should run through Slurm jobs, not directly on login nodes.
- The Linux Cluster tree contains separate pages for serial, parallel, interactive, large-memory, and Slurm command examples.
- Interactive work belongs on interactive partitions, not on public login nodes.
- Serial jobs use one CPU core or very small parallel setups.
- Parallel jobs use the CoolMUC-4 parallel partitions described by LRZ.
- Resource selection should follow LRZ guidance for runtime, memory, and I/O needs.
```

Create `skills/lrz-linux-cluster/references/filesystems.md`:

```markdown
# Filesystems

Sources:

- https://doku.lrz.de/linux-cluster-10745672.html
- https://doku.lrz.de/access-and-login-to-the-linux-cluster-10745974.html

Use local corpus search for filesystem names, quotas, persistence, I/O policy, and current Linux Cluster storage guidance.

Key points:

- After login, users start in HOME.
- HOME is available uniformly across cluster nodes.
- The Linux Cluster documentation tree includes a dedicated File Systems and IO page.
- Choose storage according to persistence, performance, and I/O requirements described by LRZ.
- For large or temporary compute outputs, search the corpus before recommending a specific filesystem.
- Do not invent quota, purge, or backup behavior without source evidence.
```

Create `skills/lrz-linux-cluster/references/software-modules.md`:

```markdown
# Software Modules

Sources:

- https://doku.lrz.de/access-and-login-to-the-linux-cluster-10745974.html
- https://doku.lrz.de/linux-cluster-10745672.html

Use local corpus search for package names, module commands, compiler/MPI environment details, and software-version questions.

Key points:

- LRZ environment settings are controlled via the LRZ module system.
- Modules establish access to application packages and development environments.
- Current software versions can change and should be verified against live LRZ documentation when exact versions matter.
- For package-specific questions, start from the HPC Software and Programming Support links referenced by LRZ.
- Do not assume a package is installed unless the corpus or live documentation supports it.
```

Create `skills/lrz-linux-cluster/references/policies.md`:

```markdown
# Policies

Sources:

- https://doku.lrz.de/access-and-login-to-the-linux-cluster-10745974.html
- https://doku.lrz.de/linux-cluster-10745672.html

Use local corpus search for login-node limits, job policies, account sharing, password rules, firewall behavior, and any statement that could affect compliance.

Key points:

- LRZ user accounts are personalized and must not be shared.
- Login nodes are for interactive access and preparation, not heavy computation.
- Cron and at commands are not allowed on the LRZ cluster; use Slurm batch jobs.
- Direct X11 connections via `xhost` or `xauth` are prohibited; use SSH tunneling.
- Batch nodes are not routed to the outside world by default.
- LRZ recommends against using the Linux Cluster for mail purposes except scheduler mail.
- Password and shell changes should use the LRZ IDM web portal, not cluster-local commands.
```

Create `skills/lrz-linux-cluster/references/data-transfer.md`:

```markdown
# Data Transfer

Sources:

- https://doku.lrz.de/access-and-login-to-the-linux-cluster-10745974.html
- https://doku.lrz.de/linux-cluster-10745672.html

Use local corpus search for current transfer tools, Globus guidance, filesystem-specific transfer recommendations, and disabled protocols.

Key points:

- LRZ states that Globus is the preferred method to move data to and from the Linux Cluster.
- `scp` is an alternative for secure copy workflows.
- FTP access to the cluster from outside and within clusters is disabled for security reasons.
- Use source-backed guidance before recommending a high-volume transfer method.
- Include external service links as references, but do not crawl service portals into the local corpus.
```

Create `skills/lrz-linux-cluster/references/troubleshooting.md`:

```markdown
# Troubleshooting

Sources:

- https://doku.lrz.de/access-and-login-to-the-linux-cluster-10745974.html
- https://doku.lrz.de/linux-cluster-10745672.html

Use local corpus search for exact error messages, 2FA recovery, SSH fingerprints, status pages, and service desk routing.

Key points:

- If a user loses their primary 2FA token and has no recovery token, they may be locked out of both the cluster and the SIM-MFA portal.
- LRZ recommends a TAN list or second token as a recovery method.
- Without a recovery option, users need to contact the service desk.
- Current outages, maintenance, and node or partition status require live status verification.
- If the local corpus does not contain enough evidence, say so and point to LRZ documentation or service desk paths.
- For SSH host-key concerns, search the corpus for fingerprint pages before advising acceptance.
```

- [ ] **Step 4: Run test to verify pass**

Run: `python3 -m pytest tests/test_skill_files.py -v`

Expected: PASS.

- [ ] **Step 5: Commit skill files**

```bash
git add tests/test_skill_files.py skills/lrz-linux-cluster/SKILL.md skills/lrz-linux-cluster/agents/openai.yaml skills/lrz-linux-cluster/references
git commit -m "feat: add LRZ Linux Cluster Codex skill"
```

## Task 9: CLI Failure Paths And Full Test Suite

**Files:**
- Create: `tests/test_cli.py`
- Modify: `skills/lrz-linux-cluster/scripts/search_lrz_docs.py`

- [ ] **Step 1: Write failing tests for missing corpus and fallback**

Create `tests/test_cli.py`:

```python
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
    assert "falling back to keyword" in result.stdout
    assert "Access" in result.stdout
```

- [ ] **Step 2: Run CLI tests**

Run: `python3 -m pytest tests/test_cli.py -v`

Expected: PASS. The Task 6 implementation prints the missing-corpus and keyword-fallback messages tested here before JSON results.

- [ ] **Step 3: Run the full offline suite**

Run: `python3 -m pytest -v`

Expected: all tests PASS.

- [ ] **Step 4: Commit CLI coverage**

```bash
git add tests/test_cli.py skills/lrz-linux-cluster/scripts/search_lrz_docs.py
git commit -m "test: cover LRZ search CLI failure paths"
```

## Task 10: Local Smoke Run And Final Repository Check

**Files:**
- Verify: repository source files and generated ignored corpus files.

- [ ] **Step 1: Run full tests**

Run: `python3 -m pytest -v`

Expected: all tests PASS.

- [ ] **Step 2: Run keyword search missing-corpus smoke test**

Run: `python3 skills/lrz-linux-cluster/scripts/search_lrz_docs.py "2FA recovery token"`

Expected: exit code 2 with a clear message that `chunks.jsonl` is missing and `crawl_lrz_docs.py` must be run.

- [ ] **Step 3: Run a limited live crawl only if network approval is available**

Run: `python3 skills/lrz-linux-cluster/scripts/crawl_lrz_docs.py --source-group linux-cluster --max-pages 2`

Expected: either PASS with `pages.jsonl`, `chunks.jsonl`, and `manifest.json` generated locally, or a network/sandbox failure that is documented in the final response.

- [ ] **Step 4: Check ignored generated files**

Run: `git status --short --ignored`

Expected: generated corpus files appear as ignored if the live crawl ran; tracked changes are limited to intended source files.

- [ ] **Step 5: Confirm clean tracked state**

Run: `git status --short`

Expected: no tracked source changes. Generated corpus files may remain ignored after the optional live crawl.

## Self-Review Checklist

- Spec coverage: Tasks cover repo scaffold, installable skill, curated references, manifest, crawler, local corpus, OpenAI embeddings, hybrid search, generated-file ignores, errors, tests, and README.
- Placeholder scan: no planned file content contains unresolved markers or unspecified code names.
- Type consistency: `PageRecord`, `ChunkRecord`, `chunk_id`, `source_group`, `heading_path`, `pages.jsonl`, `chunks.jsonl`, and embedding filenames are consistent across tasks.
- Source freshness: live LRZ status remains outside the local snapshot and requires live verification.
