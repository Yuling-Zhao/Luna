---
name: lrz-linux-cluster
description: Use when answering questions about LRZ Linux Cluster, CoolMUC, LRZ HPC login, SSH, 2FA, Slurm jobs, filesystems, modules, data transfer, policies, or troubleshooting. Uses curated references first and local hybrid retrieval over a generated LRZ documentation corpus when details or citations are needed.
---

# LRZ Linux Cluster Expert

Use this skill for LRZ Linux Cluster operational questions. Prefer concise, source-backed answers with commands only when the local references or corpus support them.

## Answering Workflow

1. Identify the topic: access/login, SSH/2FA, Slurm, filesystems, modules, policy, transfer, troubleshooting, or status.
2. If the task involves writing, reviewing, or preparing scripts for LRZ execution or submission, read `AGENT.md` before giving commands or code.
3. Read the relevant compact reference file from `references/`.
4. For detailed, uncommon, policy-sensitive, or source-sensitive questions, run local search:

```bash
python3 skills/lrz-linux-cluster/scripts/search_lrz_docs.py "<query>" --mode hybrid
```

5. Cite LRZ page titles and URLs from search results when giving operational instructions.
6. If the corpus is missing, say that the local LRZ corpus must be built with `crawl_lrz_docs.py`.
7. If embeddings are missing, use keyword results and state that semantic ranking is unavailable.
8. If embeddings exist and semantic/hybrid search is needed, `OPENAI_API_KEY` is required to embed the query.
9. For current status, maintenance, queue load, or installed software versions, verify live LRZ sources instead of relying on the local snapshot.

## Script And Submission Guardrails

For LRZ job scripts, analysis scripts, or submission planning, follow `AGENT.md`. It defines the login-node warning, Slurm-first workflow, cluster segment/resource checklist, and pre-submission review behavior.

## References

- Access and login: `references/access-login.md`
- SSH and 2FA: `references/ssh-2fa.md`
- Slurm jobs: `references/slurm-jobs.md`
- Filesystems: `references/filesystems.md`
- Software modules: `references/software-modules.md`
- Policies: `references/policies.md`
- Data transfer: `references/data-transfer.md`
- Troubleshooting: `references/troubleshooting.md`

## Refresh Commands

```bash
# Crawl into a staging directory (do not overwrite the live corpus by default).
python3 skills/lrz-linux-cluster/scripts/crawl_lrz_docs.py --source-group linux-cluster --staging

# After crawling, ask the user before publishing into `skills/lrz-linux-cluster/corpus`.
# If approved:
python3 skills/lrz-linux-cluster/scripts/publish_corpus.py --from <staging_dir_printed_by_crawler> --yes

# Optional: build embeddings for semantic/hybrid search.
OPENAI_API_KEY=... python3 skills/lrz-linux-cluster/scripts/build_embeddings.py --source-group linux-cluster
```

OpenAI is used when document embeddings are built or refreshed and when semantic/hybrid search embeds the query.
