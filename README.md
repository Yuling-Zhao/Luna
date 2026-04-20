# LRZ Linux Cluster Codex Skill

This repository contains a Codex skill and local retrieval tools for answering LRZ Linux Cluster usage questions from a local documentation snapshot.

## Layout

- `skills/lrz-linux-cluster/`: installable Codex skill
- `skills/lrz-linux-cluster/references/`: curated LRZ workflow notes
- `skills/lrz-linux-cluster/scripts/`: crawler, embedding builder, and search CLI
- `skills/lrz-linux-cluster/corpus/`: generated local documentation snapshot and indexes
- `tests/`: offline unit tests

## Refresh Documentation

```bash
python3 skills/lrz-linux-cluster/scripts/crawl_lrz_docs.py --source-group linux-cluster
```

## Build OpenAI Embeddings

```bash
OPENAI_API_KEY=... python3 skills/lrz-linux-cluster/scripts/build_embeddings.py --source-group linux-cluster
```

OpenAI is called while building document embeddings. Keyword search uses local files only; semantic and hybrid search also call OpenAI to embed the query.

## Search

```bash
python3 skills/lrz-linux-cluster/scripts/search_lrz_docs.py "2FA recovery token"
OPENAI_API_KEY=... python3 skills/lrz-linux-cluster/scripts/search_lrz_docs.py "where should I put temporary output" --mode hybrid
```

## Test

```bash
python3 -m pytest
```

## Install As A Codex Skill

Copy or symlink `skills/lrz-linux-cluster` into `~/.codex/skills/lrz-linux-cluster`.

## Live LRZ State

Cluster status, maintenance windows, queue load, and current installed software versions must be checked against live LRZ status or documentation.
