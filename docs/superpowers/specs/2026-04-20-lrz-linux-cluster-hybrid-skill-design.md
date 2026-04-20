# LRZ Linux Cluster Hybrid Skill Design

## Goal

Create a GitHub-ready repository containing an installable Codex skill that makes Codex effective at answering LRZ Linux Cluster usage questions. The first version focuses on the Linux Cluster documentation tree, while keeping the corpus and retrieval structure expandable to other LRZ HPC topics later.

## Scope

Version 1 covers the LRZ Linux Cluster tree rooted at:

- `https://doku.lrz.de/linux-cluster-10745672.html`

The initial seed page that motivated the project is:

- `https://doku.lrz.de/access-and-login-to-the-linux-cluster-10745974.html`

The skill should support questions about access and login, SSH, 2FA, Slurm jobs, filesystems, software modules, policies, data transfer, troubleshooting, CoolMUC-4, and closely related Linux Cluster pages.

The design should not crawl broader LRZ HPC areas in version 1. The corpus manifest should allow later source groups such as `supermuc-ng`, `ai-systems`, `compute-cloud`, `dss`, or `common-hpc`.

## Repository Shape

The repository root is `/Users/yu-lingzhao/Documents/LRZ/Luna`, intended to become the GitHub source of truth.

```text
Luna/
+-- skills/
|   `-- lrz-linux-cluster/
|       |-- SKILL.md
|       |-- agents/
|       |   `-- openai.yaml
|       |-- references/
|       |   |-- access-login.md
|       |   |-- ssh-2fa.md
|       |   |-- slurm-jobs.md
|       |   |-- filesystems.md
|       |   |-- software-modules.md
|       |   |-- policies.md
|       |   |-- data-transfer.md
|       |   `-- troubleshooting.md
|       |-- corpus/
|       |   |-- manifest.example.json
|       |   |-- manifest.json
|       |   |-- pages.jsonl
|       |   |-- chunks.jsonl
|       |   |-- raw/
|       |   `-- embeddings/
|       |       |-- linux-cluster.openai.text-embedding-3-small.metadata.jsonl
|       |       `-- linux-cluster.openai.text-embedding-3-small.vectors.jsonl
|       `-- scripts/
|           |-- crawl_lrz_docs.py
|           |-- build_embeddings.py
|           `-- search_lrz_docs.py
|-- tests/
|   |-- fixtures/
|   `-- test_*.py
|-- docs/
|   |-- sources.md
|   `-- superpowers/specs/
|-- README.md
`-- .gitignore
```

`skills/lrz-linux-cluster` is the installable Codex skill. The repo root is used for development, testing, and GitHub publishing. Later installation can copy or symlink the skill into `~/.codex/skills/lrz-linux-cluster`.

## Skill Behavior

The skill acts as an LRZ Linux Cluster operations assistant, not as a raw document dump.

When triggered by LRZ, CoolMUC, Linux Cluster, Slurm, SSH/2FA, filesystems, modules, transfer, or policy questions, Codex should:

- Prefer curated references for common workflows.
- Use local hybrid retrieval for detailed, uncommon, policy-sensitive, or likely-to-have-changed questions.
- Cite LRZ source page titles and URLs when giving operational instructions.
- Warn when a question depends on live state, such as current cluster status, maintenance windows, queue load, or current software versions.
- Avoid inventing LRZ-specific commands, partitions, policy details, or support procedures.
- Say when the local corpus does not contain the answer and point to the relevant LRZ documentation or support path.
- Treat account, access, SSH, 2FA, and policy topics as high-accuracy areas requiring source-backed answers.

The curated references should be compact and workflow-oriented. The corpus should preserve broader documentation text for retrieval.

## Crawler And Corpus

The crawler should fetch the Linux Cluster root page and discover child pages from the page structure. It should follow only LRZ documentation URLs under `https://doku.lrz.de/` that belong to the Linux Cluster tree.

The crawler should skip external service links such as `servicedesk.lrz.de`, `status.lrz.de`, `globus.org`, login portals, and other non-documentation targets. It should preserve those links as outgoing references when they appear on a crawled page.

The local corpus should include:

- `manifest.json`: source groups, root URLs, crawl rules, timestamps, page counts, failures, and generation settings.
- `pages.jsonl`: one normalized record per LRZ page, including page ID, source group, title, URL, parent URL, headings, extracted text, outgoing links, and fetched timestamp.
- `chunks.jsonl`: smaller searchable chunks with chunk ID, page ID, title, URL, heading path, chunk text, and token/character metadata.
- `raw/`: optional raw HTML or extracted Markdown snapshots for debugging and reproducibility.

Running the crawler again should replace generated corpus files deterministically for the selected source group.

## Hybrid Retrieval

Version 1 includes hybrid retrieval from the start.

Search combines:

- Keyword scoring for exact LRZ terms, commands, hostnames, partitions, filesystems, and policy terms.
- Semantic scoring over OpenAI-generated embedding vectors for natural-language intent and conceptual matches.
- Combined ranking, returning title, URL, heading path, score components, and short snippets.

The default search mode should be `hybrid`, with `keyword` and `semantic` modes available for debugging.

OpenAI embeddings are used for the semantic index. The default model is `text-embedding-3-small`, chosen as the cost-conscious current embedding model. The implementation should keep model/provider metadata explicit so a later OpenAI model or local embedding backend can be added without changing the skill interface.

Keyword search uses local files only. Semantic and hybrid search use local document vectors plus an OpenAI API call to embed the query at search time. OpenAI is also called when `build_embeddings.py` is run to create or refresh document vectors.

Expected commands:

```bash
python3 skills/lrz-linux-cluster/scripts/crawl_lrz_docs.py --source-group linux-cluster
OPENAI_API_KEY=... python3 skills/lrz-linux-cluster/scripts/build_embeddings.py --source-group linux-cluster
python3 skills/lrz-linux-cluster/scripts/search_lrz_docs.py "2FA recovery token"
OPENAI_API_KEY=... python3 skills/lrz-linux-cluster/scripts/search_lrz_docs.py "where should I put temporary output" --mode hybrid
```

## Update Workflow

There are three separate operations:

1. Refresh docs: fetch LRZ pages and update local corpus files.
2. Refresh embeddings: compute semantic vectors from local chunks.
3. Answer questions: search local files and cite source metadata. Keyword mode is fully local; semantic and hybrid modes embed the query with OpenAI before searching local vectors.

The skill should not crawl during normal Q&A. Refresh is manual.

For live state or time-sensitive facts, such as status, outages, maintenance, queue load, or currently installed software versions, the skill should instruct Codex to verify against live LRZ status or documentation instead of relying only on the snapshot.

## Versioning And Generated Files

Versioned files should include:

```text
README.md
.gitignore
skills/lrz-linux-cluster/SKILL.md
skills/lrz-linux-cluster/agents/openai.yaml
skills/lrz-linux-cluster/references/*.md
skills/lrz-linux-cluster/scripts/*.py
skills/lrz-linux-cluster/corpus/manifest.example.json
docs/sources.md
tests/
```

Generated local files should be ignored by default:

```text
skills/lrz-linux-cluster/corpus/manifest.json
skills/lrz-linux-cluster/corpus/pages.jsonl
skills/lrz-linux-cluster/corpus/chunks.jsonl
skills/lrz-linux-cluster/corpus/raw/
skills/lrz-linux-cluster/corpus/embeddings/
```

The default GitHub repo should not commit the full generated LRZ corpus until documentation reuse/licensing and repo size are checked. The repo remains reproducible because scripts and source group definitions are versioned.

## Error Handling

The scripts and skill should handle common failure modes explicitly:

- Missing corpus: explain that the crawler must be run.
- Missing embeddings: fall back to keyword search and state that semantic search is unavailable.
- Missing `OPENAI_API_KEY` during embedding build or semantic/hybrid search with available embeddings: exit with a clear setup message.
- Failed LRZ fetches: record failures in the manifest and exit nonzero.
- Empty or malformed pages: skip with a manifest warning.
- No relevant search result: say the local corpus did not contain enough evidence and suggest checking LRZ docs or support.

## Testing

Tests should avoid depending on live network by default.

Required coverage:

- URL filtering for Linux Cluster pages versus external or out-of-scope links.
- HTML extraction from saved LRZ-like fixtures.
- Chunking behavior and chunk metadata.
- Keyword scoring for exact terms such as `cool.hpc.lrz.de`, `2FA`, `sbatch`, and `SCRATCH_DSS`.
- Cosine similarity over stored vectors.
- Hybrid ranking that combines keyword and semantic scores.
- CLI behavior for missing corpus, missing embeddings, and search results.

A live crawl smoke test can be provided separately, but it should not run as part of the default unit test suite.

## GitHub Readiness

Initialize this directory as a git repository. Add a README explaining purpose, installation, local refresh, embedding generation, search, and future expansion. Keep generated corpus ignored by default.

When the user wants the skill globally available in Codex, install it by copying or symlinking:

```text
skills/lrz-linux-cluster -> ~/.codex/skills/lrz-linux-cluster
```

## Approved Decisions

- Build a project-local GitHub-ready repository.
- Create a hybrid Codex skill rather than a standalone RAG app.
- Scope version 1 to the LRZ Linux Cluster documentation tree.
- Preserve ability to add broader LRZ HPC source groups later.
- Use local documentation snapshots for normal Q&A.
- Use hybrid retrieval from version 1.
- Use OpenAI embeddings with `text-embedding-3-small` as the initial default.
- Keep full generated corpus ignored by default until reuse/licensing and repo size are checked.
