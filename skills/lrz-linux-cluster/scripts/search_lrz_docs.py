#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
import os
import sys
from pathlib import Path

from lrz_docs.corpus_io import read_jsonl
from lrz_docs.openai_embed import EmbeddingError, embed_texts
from lrz_docs.search import search_chunks
from lrz_docs.vectors import load_vectors


def main() -> int:
    parser = argparse.ArgumentParser(description="Search the local LRZ documentation corpus.")
    parser.add_argument("query")
    parser.add_argument("--mode", choices=["keyword", "semantic", "hybrid"], default="hybrid")
    parser.add_argument("--limit", type=int, default=5)
    parser.add_argument("--model", default="text-embedding-3-small")
    parser.add_argument("--source-group", default="linux-cluster")
    parser.add_argument("--corpus-dir", type=Path, default=Path(__file__).resolve().parents[1] / "corpus")
    args = parser.parse_args()

    chunks_path = args.corpus_dir / "chunks.jsonl"
    if not chunks_path.exists():
        print(f"Missing corpus chunks: {chunks_path}")
        print("Run crawl_lrz_docs.py before searching.")
        return 2

    chunks = [chunk for chunk in read_jsonl(chunks_path) if chunk.get("source_group") == args.source_group]
    vectors = {}
    query_vector = None
    if args.mode in {"semantic", "hybrid"}:
        vectors_path = args.corpus_dir / "embeddings" / f"{args.source_group}.openai.{args.model}.vectors.jsonl"
        if vectors_path.exists():
            api_key = os.environ.get("OPENAI_API_KEY")
            if not api_key:
                print("OPENAI_API_KEY is required for semantic or hybrid search with embeddings.")
                return 2
            vectors = load_vectors(vectors_path)
            try:
                query_vector = embed_texts(api_key, [args.query], args.model)[0]
            except EmbeddingError as exc:
                print(str(exc))
                return 2
        elif args.mode == "semantic":
            print(f"Missing embeddings: {vectors_path}")
            return 2
        else:
            print("Embeddings missing; falling back to keyword search.", file=sys.stderr)
            args.mode = "keyword"

    results = search_chunks(args.query, chunks, query_vector=query_vector, vectors=vectors, mode=args.mode, limit=args.limit)
    print(json.dumps(results, indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
