# Papers

One folder per paper built on the RAGFailBench platform.

| Folder | Paper | Venue | Status |
|---|---|---|---|
| [`bigdata2026-ragfailbench/`](bigdata2026-ragfailbench/) | RAGFailBench: Automated Construction and Controllable Failure-Injection Benchmarking for RAG | IEEE BigData 2026 | published · tag `bigdata2026-camera-ready` |
| [`p21-rl-robust-rag/`](p21-rl-robust-rag/) | Paper 2.1: reinforcement learning for robust RAG (working title) | TBD | in progress: P1 fundamentals |

## Conventions

- **Name**: `<venue><year>-<short-title>`, lowercase, e.g. `acl2027-retriever-regression`.
  Create one with `make new-paper NAME=...` from the repo root; it copies [`_template/`](_template/).
- **Self-contained**: a paper's `configs/`, `data/`, `reports/`, `reviews/`, `scripts/`, `paper/`
  and `notes/` stay in its folder. Run commands from the paper folder; configs use
  `paths.data_dir: data` and `paths.reports_dir: reports`, which resolve inside it.
- **Shared code goes in the platform**: anything a second paper could use (a new operator, source,
  metric or experiment) belongs in `src/ragfailbench/` with unit tests. Paper folders hold only
  configs, analysis scripts and outputs.
- **Don't break published papers**: a platform change must not alter a published paper's numbers
  without a note. Their committed run data lets `make tables` in that folder check this without
  model access.
- **Freeze on publication**: tag the camera-ready state (`git tag -a <folder>-camera-ready`) and
  link the tag from the paper's README.
- **Shared corpora**: if a paper reuses another paper's corpus, copy that paper's
  `data/runs/<corpus_run>/` (`1_raw/`–`3_processed/`) into this folder's `data/runs/`, then use
  `ragfailbench stability-freeze` / `stability-run` here as usual, and name the source in the README.
- **Secrets**: one `.env` at the repo root serves all papers. Reviewer comments and other
  confidential files go in `notes/review_reports.md` (git-ignored) or another ignored path.
