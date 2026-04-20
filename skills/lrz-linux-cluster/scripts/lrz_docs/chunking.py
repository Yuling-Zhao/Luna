from __future__ import annotations

from .models import ChunkRecord, PageRecord


def chunk_page(page: PageRecord, max_chars: int = 1800, overlap_chars: int = 200) -> list[ChunkRecord]:
    if max_chars <= 0:
        raise ValueError("max_chars must be positive")
    if overlap_chars < 0:
        raise ValueError("overlap_chars must be non-negative")
    if overlap_chars >= max_chars:
        raise ValueError("overlap_chars must be smaller than max_chars")
    text = "\n".join(line.strip() for line in page.text.splitlines() if line.strip())
    if not text:
        return []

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
        next_start = max(0, end - overlap_chars)
        start = next_start if next_start > start else end
    return chunks
