from lrz_docs.chunking import chunk_page
from lrz_docs.models import PageRecord
import pytest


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


def test_chunk_page_rejects_invalid_sizes():
    page = PageRecord(
        page_id="linux-cluster-10745672",
        source_group="linux-cluster",
        title="Linux Cluster",
        url="https://doku.lrz.de/linux-cluster-10745672.html",
        parent_url=None,
        headings=[],
        text="2FA is mandatory.",
        outgoing_links=[],
        fetched_at="2026-04-20T12:00:00Z",
    )
    with pytest.raises(ValueError, match="max_chars must be positive"):
        chunk_page(page, max_chars=0, overlap_chars=0)
    with pytest.raises(ValueError, match="overlap_chars must be non-negative"):
        chunk_page(page, max_chars=100, overlap_chars=-1)
