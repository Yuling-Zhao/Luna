from __future__ import annotations

from urllib.parse import urljoin, urlparse


LRZ_DOC_HOST = "doku.lrz.de"


def normalize_url(href: str, base_url: str) -> str:
    return urljoin(base_url, href).split("#", 1)[0]


def _normalized_host(url: str) -> str:
    parsed = urlparse(url)
    return (parsed.hostname or "").lower()


def is_http_url(url: str) -> bool:
    return urlparse(url).scheme in {"http", "https"}


def is_lrz_doc_url(url: str) -> bool:
    parsed = urlparse(url)
    return is_http_url(url) and _normalized_host(url) == LRZ_DOC_HOST and parsed.path.endswith(".html")


def is_external_link(url: str) -> bool:
    parsed = urlparse(url)
    return is_http_url(url) and bool(parsed.netloc) and _normalized_host(url) != LRZ_DOC_HOST


def page_id_from_url(url: str) -> str:
    name = urlparse(url).path.rsplit("/", 1)[-1]
    return name.removesuffix(".html")
