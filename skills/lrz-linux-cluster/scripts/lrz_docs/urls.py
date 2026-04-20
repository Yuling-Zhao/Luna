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
