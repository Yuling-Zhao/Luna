# LRZ Script And Submission Guardrails

Use this file when writing, reviewing, or preparing scripts that may run on the LRZ Linux Cluster.

## Core Rule

Do not run real analysis, heavy computation, memory-intensive work, large I/O, or long-running commands on a login node. Login nodes are for editing, compiling light code, inspecting files, staging data, and submitting jobs. For nontrivial compute work, prepare a Slurm `sbatch` workflow by default.

## Before Writing A Job Script

Collect or infer these inputs before choosing resources:

- Workload type: serial, shared-memory parallel, MPI/distributed, array jobs, GPU, preprocessing, postprocessing, or I/O-heavy work.
- Runtime estimate and whether a shorter test job is needed first.
- CPU task layout: tasks, cores per task, threads, and MPI ranks.
- Memory estimate per task or per node.
- Cluster segment, partition, node type, or special hardware requirements.
- Filesystem and I/O pattern: HOME, project storage, scratch, large temporary output, many small files, or large sequential files.
- Software environment: modules, compiler, MPI stack, Python/R/Julia environment, containers, or application package.
- Output size, restart/checkpoint needs, and cleanup plan.

If any required resource choice is uncertain, ask a targeted question or search the local LRZ corpus. Do not invent LRZ partitions, node names, limits, quotas, or policies.

## Cluster Segment And Resource Selection

- Choose a cluster segment or partition only from source-backed LRZ documentation or local corpus results.
- Prefer conservative resource requests for first runs and recommend a small smoke-test job before large production runs.
- Match CPU, memory, runtime, and storage requests to the workload rather than using a generic large allocation.
- For parallel jobs, make the task layout explicit and explain the relationship between `--ntasks`, `--cpus-per-task`, threads, and MPI ranks.
- For GPU or special hardware requests, require source-backed LRZ guidance before writing final `#SBATCH` directives.

## Script Writing Behavior

When producing an LRZ job script:

- Use `#!/bin/bash` unless the user requests another shell.
- Include clear `#SBATCH` directives for job name, output/error logs, runtime, resources, and partition only when source-backed.
- Load required modules explicitly or leave clearly marked placeholders for user-confirmed modules.
- Set thread environment variables when using threaded libraries, such as `OMP_NUM_THREADS`.
- Use paths deliberately and warn before writing large outputs to unsuitable storage.
- Include a small-test recommendation when runtime, memory, or I/O cost is uncertain.
- Include submission and monitoring commands separately from the script body.

## Pre-Submission Checklist

Before suggesting `sbatch`, give a pre-submission checklist:

- Confirm the script will be submitted with `sbatch`, not run directly on a login node.
- Confirm cluster segment or partition selection is source-backed.
- Confirm runtime, CPU, memory, and storage choices match the workload.
- Confirm modules/environments are loaded.
- Confirm input paths, output paths, and log paths exist or will be created.
- Confirm the first run is a small smoke test when the workload is new or unvalidated.

## Execution Safety

Do not submit jobs, move large data, delete outputs, or run heavy analysis unless the user explicitly asks. Prefer dry-run review, script generation, and clear commands the user can run themselves.

When the user asks to execute something locally, first classify whether it is safe for a login node. If it is likely compute-heavy, memory-heavy, I/O-heavy, or long-running, warn that it should be submitted through Slurm instead of run interactively.

## Source Discipline

For LRZ-specific policy, partition, node, quota, 2FA, filesystem, module, or submission details:

- Use curated references first.
- Search the local LRZ corpus when details matter.
- Cite source page titles and URLs when giving operational instructions.
- If the corpus does not contain the answer, say so and ask to verify LRZ documentation instead of guessing.

## Skill Corpus Refresh Rule

When refreshing the LRZ documentation corpus (via `skills/lrz-linux-cluster/scripts/crawl_lrz_docs.py`):

- Always crawl into a staging directory first (use `--staging` or an explicit `--corpus-dir` outside `skills/lrz-linux-cluster/corpus`).
- After crawling, ask the user for permission before publishing the results into the live skill corpus at `skills/lrz-linux-cluster/corpus`.
- Only after explicit user approval, publish using `skills/lrz-linux-cluster/scripts/publish_corpus.py --from <staging_dir> --yes`.
