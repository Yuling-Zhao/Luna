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
