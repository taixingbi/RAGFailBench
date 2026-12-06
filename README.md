# RAGFailBench

**Regenerable, failure-aware benchmarks for retrieval-augmented generation (RAG).**

RAGFailBench builds a validated QA benchmark from a document corpus, turns every question into
labeled failure cases (missing evidence, conflicting documents, split chunks, distracting or
reordered context), and reports how much each failure type costs a model. When the corpus
changes, you re-run the pipeline on the new snapshot and compare the two runs with a
per-operator regression gate.

```
corpus snapshot → QA generation → rule + judge + baseline validation → failure injection → evaluation → regression gate
                                              └── sampled human audit
```

This repository is the shared platform (`src/ragfailbench/`) plus one folder per paper built on
it (`papers/`).

## Papers

| ID | Paper | Venue | Folder |
|---|---|---|---|
| Paper 1 | RAGFailBench: Automated Construction and Controllable Failure-Injection Benchmarking for Retrieval-Augmented Generation | IEEE BigData 2026 | [`papers/bigdata2026-ragfailbench/`](papers/bigdata2026-ragfailbench/) ([PDF](papers/bigdata2026-ragfailbench/paper/IEEE%20BigData2026%20-%20RAGFailBench.pdf)) |
| Paper 2 | Reinforcement learning for robust RAG answer generation (working title; paused) | TBD | [`papers/p21-rl-robust-rag/`](papers/p21-rl-robust-rag/) |
| Paper 3 | Learning to generate valid RAG failures: reinforcement learning for automated failure injection (working title; active) | TBD | [`papers/p3-adaptive-failure-synthesis/`](papers/p3-adaptive-failure-synthesis/) |

Paper numbers are internal research identifiers; Papers 1 and 2 were previously called Paper 2.0
and Paper 2.1. Status, roadmap and the identifier mapping: [`papers/README.md`](papers/README.md).

**Coming from the BigData 2026 paper?** Its findings, data, and reproduction steps are in
[`papers/bigdata2026-ragfailbench/`](papers/bigdata2026-ragfailbench/). The repository exactly as
it was at camera-ready time is tagged
[`bigdata2026-camera-ready`](https://github.com/taixingbi/RAGFailBench/tree/bigdata2026-camera-ready).

## Failure operators

Each operator keeps the question and answer, rewrites the context, and comes in three
severities. Every case, clean or failure, shows the model the same number of passages
(`failure_generation.context_chunk_budget`, eight in the BigData 2026 paper).

| Operator | Simulates | Expected | Severity (low / medium / high) |
|---|---|---|---|
| `missing_evidence` | evidence never retrieved | abstain | other pages only / nearby passages of the source page / source passage with the answer sentence deleted |
| `hard_negative` | near-miss retrieval | abstain | 2 / 4 / 8 related passages without the answer |
| `conflict` | stale document still indexed | answer or flag | a copy of the gold passage with a different answer, placed after the gold passage / before it / twice before it (gold last) |
| `context_noise` | noisy retrieval | answer | 2 / 4 / 6 of the 7 other passages are topically similar |
| `chunk_boundary` | bad chunking | answer | answer sentence split into 2 adjacent pieces / 2 pieces with a distractor between / 3 pieces |
| `evidence_position` | ranking / ordering | answer | correct passage first / middle / last |

Cases that should make the model abstain are checked for any leftover form of the answer and
audited by an independent LLM judge.

## Quick start

```bash
make setup && make test
cp .env.example .env          # model endpoints: see docs/models.md
make smoke                    # small end-to-end run; scratch output in ./data and ./reports (git-ignored)
```

Pipeline commands take a config; run them from the paper folder that owns the config, since
`paths.data_dir` / `paths.reports_dir` are relative to the working directory:

```bash
cd papers/<paper>
RFB="../../.venv/bin/python -m ragfailbench"
C=configs/<run>.yaml
$RFB generate-qa -c $C            # candidate QA with supporting sentences
$RFB validate -c $C               # rules, LLM judge, baseline test
$RFB select-seeds -c $C           # stratified clean seeds
$RFB generate-alternates -c $C    # alternates for the conflict operator
$RFB inject-failures -c $C --judge
$RFB evaluate -c $C
$RFB report -c $C                 # reports/<run_id>/
$RFB export-review -c $C          # human-review sheets
$RFB regression-gate --baseline-run <old_run> --candidate-run <new_run> --unpaired
```

The gate reports FAIL for a model × condition when the score drops by more than 5 points and the
95% bootstrap CI of the drop lies below zero.

Models are called through an OpenAI-compatible endpoint (see [`docs/models.md`](docs/models.md)
and [`docs/example-inference.md`](docs/example-inference.md)). Corpus ingest uses the MediaWiki
API; other sources plug in through `src/ragfailbench/sources/`.

## Starting a new paper

```bash
make new-paper NAME=<venue><year>-<short-title>     # copies papers/_template/
cd papers/<venue><year>-<short-title>
make build seeds evaluate report
```

Each paper folder owns its `configs/`, `data/`, `reports/`, `reviews/`, analysis `scripts/`,
`paper/` (LaTeX) and `notes/`. See [`papers/README.md`](papers/README.md) for the conventions.

## Layout

```
src/ragfailbench/   # the platform, shared by all papers
├── sources/        # MediaWiki ingest, snapshot re-fetch
├── processing/     # filter, clean, dedup, chunk
├── generation/     # QA generation, conflict alternates
├── validation/     # rules, judge, baseline, seed selection, seed filter
├── failures/       # failure operators + verification
├── evaluation/     # metrics, runner, conflict outcomes
├── reporting/      # reports, human-review export
└── experiments/    # multi-seed stability, regression gate
schemas/            # JSON schemas of the pipeline records
tests/              # platform unit tests (CI)
configs/smoke.yaml  # platform smoke config
scripts/            # platform utilities (model smoke test)
docs/               # model endpoints, inference examples
papers/             # one self-contained folder per paper, plus _template/
```

## Citation

If you use the platform, please cite the BigData 2026 paper (BibTeX in
[`papers/bigdata2026-ragfailbench/README.md`](papers/bigdata2026-ragfailbench/README.md#citation)).

## License

MIT, see [`LICENSE`](LICENSE).
