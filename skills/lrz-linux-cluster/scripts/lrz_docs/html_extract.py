from __future__ import annotations

from html.parser import HTMLParser

from .models import PageRecord
from .urls import is_http_url, normalize_url, page_id_from_url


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
                    if value.strip().startswith("#"):
                        continue
                    normalized = normalize_url(value, self.base_url)
                    if is_http_url(normalized):
                        self.links.append(normalized)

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
