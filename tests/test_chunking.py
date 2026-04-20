from multiprocessing import Process, Queue

import pytest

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


def test_chunk_page_validates_sizes_before_empty_text():
    page = PageRecord(
        page_id="empty",
        source_group="linux-cluster",
        title="Empty",
        url="https://doku.lrz.de/empty.html",
        parent_url=None,
        headings=[],
        text="",
        outgoing_links=[],
        fetched_at="2026-04-20T12:00:00Z",
    )
    with pytest.raises(ValueError, match="max_chars must be positive"):
        chunk_page(page, max_chars=0, overlap_chars=0)


def _chunk_with_small_window(queue: Queue):
    page = PageRecord(
        page_id="small-window",
        source_group="linux-cluster",
        title="Small Window",
        url="https://doku.lrz.de/small-window.html",
        parent_url=None,
        headings=[],
        text=("short " * 30).strip(),
        outgoing_links=[],
        fetched_at="2026-04-20T12:00:00Z",
    )
    queue.put([chunk.char_start for chunk in chunk_page(page, max_chars=20, overlap_chars=15)])


def test_chunk_page_makes_forward_progress_with_small_windows():
    queue = Queue()
    process = Process(target=_chunk_with_small_window, args=(queue,))
    process.start()
    process.join(timeout=2)
    if process.is_alive():
        process.terminate()
        process.join()
        pytest.fail("chunk_page did not make forward progress")
    starts = queue.get_nowait()
    assert starts == sorted(set(starts))
