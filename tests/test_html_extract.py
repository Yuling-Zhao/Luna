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


def test_extract_page_ignores_fragment_only_and_non_http_links():
    html = """
    <html>
      <body>
        <a href="#local">Local anchor</a>
        <a href="mailto:support@example.com">Mail</a>
        <a href="javascript:alert('x')">Script</a>
        <a href="https://doku.lrz.de/linux-cluster-10745672.html#heading">Doc</a>
      </body>
    </html>
    """
    page = extract_page(
        html=html,
        url="https://doku.lrz.de/linux-cluster-10745672.html",
        source_group="linux-cluster",
        parent_url=None,
        fetched_at="2026-04-20T12:00:00Z",
    )
    assert page.outgoing_links == ["https://doku.lrz.de/linux-cluster-10745672.html"]


def test_extract_page_does_not_emit_fragment_only_self_links():
    html = """
    <html>
      <body>
        <a href="#local">Local anchor</a>
      </body>
    </html>
    """
    page = extract_page(
        html=html,
        url="https://doku.lrz.de/linux-cluster-10745672.html",
        source_group="linux-cluster",
        parent_url=None,
        fetched_at="2026-04-20T12:00:00Z",
    )
    assert page.outgoing_links == []
