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
