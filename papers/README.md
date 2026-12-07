# Papers

Research portfolio built on the RAGFailBench platform, with one folder per paper. Paper numbers are
internal research identifiers, not software versions or publication IDs. Each paper has its own
phase numbering, so refer to phases with the paper: `Paper 2 / P1-D`, `Paper 3 / P0`.

| ID | Previous ID | Folder | Research direction | Venue | Status |
|---|---|---|---|---|---|
| **Paper 1** | Paper 2.0 | [`bigdata2026-ragfailbench/`](bigdata2026-ragfailbench/) | RAGFailBench: failure-aware RAG evaluation (automated construction and controllable failure injection) | IEEE BigData 2026 | **accepted** · frozen · tag `bigdata2026-camera-ready` |
| **Paper 2** | Paper 2.1 | [`p21-rl-robust-rag/`](p21-rl-robust-rag/) | RL for robust RAG answer generation (model optimization) | TBD | **paused** after `Paper 2 / P1-C` (2026-12-06) |
| **Paper 3** | (new) | [`p3-adaptive-failure-synthesis/`](p3-adaptive-failure-synthesis/) | Learning to generate valid RAG failures: RL (GRPO) for automated failure injection (data optimization; bandit direction P0–P2 completed and preserved) | TBD | **active, highest priority** · `Paper 3 / RL-P4a` done: G-P4a pass, three GRPO seeds all beat original best-of-8 at best-of-4 (+6.8 pp, seed + page CI > 0); awaiting approval of RL-P4b |

## Status and roadmap

| Paper | Done | Next | Resume / start condition |
|---|---|---|---|
| Paper 1 | camera-ready, artifacts frozen, `make check-paper` reproduces every table | none; no changes | n/a |
| Paper 2 | `P0` assessment; `P1-A` bandits, `P1-B` MDP and Q-learning, `P1-C` policy gradients and GAE (54 CPU tests); read-only AWS preflight | `Paper 2 / P1-D` (PPO, GRPO, toy RAG reward hacking), never started | author's decision to resume; plan and phase numbers unchanged ([RESEARCH_PLAN](p21-rl-robust-rag/docs/RESEARCH_PLAN.md) §9) |
| Paper 3 | bandit direction `P0`–`P2` (preserved); RL `RL-P0` design, `RL-P1` offline implementation, `RL-P2` GPU pilot (≈ $2.58); `RL-P3a` GRPO vs. prompt optimisation vs. best-of-N ($12.65, gate no-go); `RL-P3b` training- vs. inference-time scaling on fresh data ($5.01, primary supported); `RL-P4a` multi-seed replication ($20.52, G-P4a pass) | `Paper 3 / RL-P4b`: step scaling (≈ $16 of the remaining $59.48 RL-P4 budget), after P3.1's Bedrock windows | author's approval |

Paper 3 phases: P0 literature and design · P1 Bedrock Runtime integration and regression testing ·
P2 multi-model synthesis baselines · P3 reward design and contextual bandit · P4 comparative
experiments and generalization · P5 optional GRPO generator training (separate approval).

### Identifier history

- Until 2026-12-06 the BigData 2026 paper was called "Paper 2.0" and the RL project "Paper 2.1".
  Commits, decision logs, module notes and code comments written before then keep those names.
- Folders keep their original names (see the dependency notes in the root [CLAUDE.md](../CLAUDE.md)).

## Conventions

- **Name**: `<venue><year>-<short-title>`, lowercase, e.g. `acl2027-retriever-regression`, for a paper
  with a venue; before that, `p<N>-<short-title>` after its internal ID. Folders are not renamed
  later without checking what references them. Create one with `make new-paper NAME=...` from the repo root; it copies [`_template/`](_template/).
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
