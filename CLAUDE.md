# CLAUDE.md

Guidance for Claude Code in this repository: the shared RAGFailBench platform (`src/ragfailbench/`)
and one folder per research paper (`papers/`). Portfolio and status: [papers/README.md](papers/README.md).

## Paper identifiers

Paper numbers are internal research IDs. They are not software versions or publication IDs.
Older documents and commits use the previous IDs; they are kept as written, not rewritten.

| ID | Previous ID | Folder | Direction | Status |
|---|---|---|---|---|
| Paper 1 | Paper 2.0 | `papers/bigdata2026-ragfailbench/` | RAGFailBench, failure-aware RAG evaluation (IEEE BigData 2026) | accepted, frozen |
| Paper 2 | Paper 2.1 | `papers/p21-rl-robust-rag/` | RL for robust RAG answer generation | paused after P1-C |
| Paper 3 | (new) | `papers/p3-adaptive-failure-synthesis/` | RL (GRPO) for automated RAG failure injection; earlier bandit direction P0–P2 preserved | active, highest priority |

- Each paper has its own phase numbers. Always write fully qualified IDs, such as
  `Paper 2 / P1-D` or `Paper 3 / P0`, never a bare `P1`.
- Folder names are not renamed when an ID changes. `bigdata2026-ragfailbench` is referenced by the
  camera-ready tag, the paper's README and citation, and the root Makefile. `p21-rl-robust-rag` is
  referenced by `pyproject.toml` (test paths, `pythonpath`), CI and its own docs.

## Rules

- **Git:** work and commit on `main`, with no feature branches. Commit only when the author
  approves, and never push without approval.
- **Paper 1 is frozen.** Never modify `papers/bigdata2026-ragfailbench/` or the tag
  `bigdata2026-camera-ready`. `ragfailbench evaluate` writes into run folders, so never run it on
  Paper 1 paths. Check reproducibility only in a temporary copy: `make check-paper` (from the
  repo root).
- **Platform changes** must be backward compatible and tested, and `make check-paper` must still
  pass afterwards.
- **Compute:** never use or access the local GPUs; they are occupied by other work. GPU work
  runs on AWS EC2, and only after separate approval. Hosted-model calls go through AWS Bedrock.
- **Approval first:** get approval before any paid API call, AWS resource launch, quota request
  or model training. Never change IAM roles, policies or credentials. Never create access keys.
  Keep account IDs and secrets out of logs and Git (`infra/aws.local.env` and `preflight-out/`
  are ignored).
- **Research claims:** state no novelty before a literature review supports it. Record negative
  and inconclusive results, and select models and settings on dev data, never on the final
  evaluation data.

## Commands

```bash
make setup && make test        # platform + paper tests (CPU)
make lint
make check-paper               # Paper 1 rebuild in a temp copy, diffed against the committed outputs
make -C papers/p21-rl-robust-rag test p1a p1b p1c preflight   # Paper 2 (CPU; preflight is read-only AWS)
```

Pipeline commands run from the paper folder that owns the config, because `paths.data_dir` and
`paths.reports_dir` are relative to the working directory.
