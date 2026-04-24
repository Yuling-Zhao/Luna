#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
import shutil
import sys
from datetime import datetime, timezone
from pathlib import Path


def utc_now_compact() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).strftime("%Y%m%dT%H%M%SZ")


def read_manifest(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def ensure_source_ok(source_dir: Path, force: bool) -> None:
    manifest_path = source_dir / "manifest.json"
    pages_path = source_dir / "pages.jsonl"
    chunks_path = source_dir / "chunks.jsonl"
    missing = [p for p in [manifest_path, pages_path, chunks_path] if not p.exists()]
    if missing:
        missing_str = ", ".join(str(p) for p in missing)
        raise ValueError(f"Missing required source files: {missing_str}")

    if not force:
        if pages_path.stat().st_size == 0 or chunks_path.stat().st_size == 0:
            raise ValueError("Refusing to publish an empty corpus (use --force to override).")
        manifest = read_manifest(manifest_path)
        if manifest.get("page_count", 0) <= 0 or manifest.get("chunk_count", 0) <= 0:
            raise ValueError("Refusing to publish a corpus with 0 pages/chunks (use --force to override).")


def copy_file(src: Path, dst: Path) -> None:
    dst.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(src, dst)


def copy_dir(src: Path, dst: Path) -> None:
    if dst.exists():
        shutil.rmtree(dst)
    shutil.copytree(src, dst)


def main() -> int:
    parser = argparse.ArgumentParser(description="Publish a crawled LRZ corpus into the skill corpus directory.")
    parser.add_argument("--from", dest="source_dir", type=Path, required=True, help="Source corpus directory (e.g. a staging crawl).")
    parser.add_argument("--to", dest="target_dir", type=Path, default=Path(__file__).resolve().parents[1] / "corpus", help="Target corpus directory.")
    parser.add_argument("--backup", dest="backup_dir", type=Path, help="Where to store a backup of the existing target corpus.")
    parser.add_argument("--yes", action="store_true", help="Actually write/overwrite the target corpus.")
    parser.add_argument("--force", action="store_true", help="Allow publishing even if corpus appears empty.")
    args = parser.parse_args()

    source_dir = args.source_dir.resolve()
    target_dir = args.target_dir.resolve()

    if not args.yes:
        print("Dry run. Re-run with --yes to publish.", file=sys.stderr)
        print(f"Would publish from: {source_dir}", file=sys.stderr)
        print(f"Would publish to:   {target_dir}", file=sys.stderr)
        return 2

    if source_dir == target_dir:
        print("Source and target are the same directory; refusing.", file=sys.stderr)
        return 2
    if str(source_dir).startswith(str(target_dir) + "/"):
        print("Source is inside target; refusing to avoid recursive copy.", file=sys.stderr)
        return 2

    try:
        ensure_source_ok(source_dir, force=args.force)
    except ValueError as exc:
        print(str(exc), file=sys.stderr)
        return 2

    backup_dir = args.backup_dir
    if backup_dir is None:
        backup_dir = target_dir / "backups" / utc_now_compact()

    backup_dir.mkdir(parents=True, exist_ok=True)
    for name in ["manifest.json", "pages.jsonl", "chunks.jsonl"]:
        path = target_dir / name
        if path.exists():
            copy_file(path, backup_dir / name)
    embeddings_dir = target_dir / "embeddings"
    if embeddings_dir.exists():
        copy_dir(embeddings_dir, backup_dir / "embeddings")

    copy_file(source_dir / "manifest.json", target_dir / "manifest.json")
    copy_file(source_dir / "pages.jsonl", target_dir / "pages.jsonl")
    copy_file(source_dir / "chunks.jsonl", target_dir / "chunks.jsonl")
    if (source_dir / "embeddings").exists():
        copy_dir(source_dir / "embeddings", target_dir / "embeddings")

    print(f"Published corpus to: {target_dir}")
    print(f"Backup saved to:     {backup_dir}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

