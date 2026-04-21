#!/usr/bin/env python3
from __future__ import annotations

import argparse
import os
import sys
from pathlib import Path

from lrz_docs.corpus_io import read_jsonl, write_jsonl
from lrz_docs.openai_embed import EmbeddingError, embed_texts


def batched(records: list[dict], size: int) -> list[list[dict]]:
    return [records[index : index + size] for index in range(0, len(records), size)]


def main() -> int:
    parser = argparse.ArgumentParser(description="Build OpenAI embeddings for local LRZ chunks.")
    parser.add_argument("--source-group", default="linux-cluster")
    parser.add_argument("--model", default="text-embedding-3-small")
    parser.add_argument("--batch-size", type=int, default=64)
    parser.add_argument("--corpus-dir", type=Path, default=Path(__file__).resolve().parents[1] / "corpus")
    args = parser.parse_args()

    if args.batch_size <= 0:
        print("batch-size must be positive.", file=sys.stderr)
        return 2

    api_key = os.environ.get("OPENAI_API_KEY")
    if not api_key:
        print("OPENAI_API_KEY is required to build embeddings.", file=sys.stderr)
        return 2

    chunks_path = args.corpus_dir / "chunks.jsonl"
    if not chunks_path.exists():
        print(f"Missing chunks file: {chunks_path}", file=sys.stderr)
        return 2

    chunks = [chunk for chunk in read_jsonl(chunks_path) if chunk.get("source_group") == args.source_group]
    if not chunks:
        print(f"No chunks found for source group: {args.source_group}", file=sys.stderr)
        return 2
    output_dir = args.corpus_dir / "embeddings"
    output_path = output_dir / f"{args.source_group}.openai.{args.model}.vectors.jsonl"
    metadata_path = output_dir / f"{args.source_group}.openai.{args.model}.metadata.jsonl"

    vector_records = []
    metadata_records = []
    try:
        for batch in batched(chunks, args.batch_size):
            embeddings = embed_texts(api_key, [record["text"] for record in batch], args.model)
            if len(embeddings) != len(batch):
                print(
                    f"Embedding count mismatch: expected {len(batch)}, received {len(embeddings)}.",
                    file=sys.stderr,
                )
                return 2
            for record, embedding in zip(batch, embeddings):
                vector_records.append({"chunk_id": record["chunk_id"], "embedding": embedding})
                metadata_records.append(
                    {
                        "chunk_id": record["chunk_id"],
                        "source_group": record["source_group"],
                        "title": record["title"],
                        "url": record["url"],
                        "model": args.model,
                        "provider": "openai",
                    }
                )
    except EmbeddingError as exc:
        print(str(exc), file=sys.stderr)
        return 2

    write_jsonl(output_path, vector_records)
    write_jsonl(metadata_path, metadata_records)
    print(f"Wrote {len(vector_records)} embeddings to {output_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
