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
