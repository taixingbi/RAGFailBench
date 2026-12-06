# RAGFailBench — IEEE BigData 2026

📄 **RAGFailBench: Automated Construction and Controllable Failure-Injection Benchmarking for
Retrieval-Augmented Generation** (IEEE BigData 2026):
[PDF](paper/IEEE%20BigData2026%20-%20RAGFailBench.pdf) · [LaTeX](paper/)

The paper cites `github.com/taixingbi/RAGFailBench`. The repository exactly as it was at
camera-ready time is tagged
[`bigdata2026-camera-ready`](https://github.com/taixingbi/RAGFailBench/tree/bigdata2026-camera-ready).
On `main`, everything for this paper lives in this folder.

## Key findings

On a 768-page English Wikipedia corpus, three seeded runs, three models on Amazon Bedrock
(nova-pro, Llama 3.3 70B, gpt-oss-120b):

- **Conflicting evidence is the hardest failure for every model.** With the correct passage
  still present next to a copy that differs only in the answer, models lose 26.6–30.4 points and
  silently adopt the wrong value in a fifth to a quarter of cases. Letting the model flag a
  conflict raises acknowledgement from 11–35% to 59–85%.
- **Models abstain well when evidence is absent** (92–98% correct abstention).
- **Distractors and evidence position cost nothing with eight passages**, and splitting the
  answer sentence across chunks costs gpt-oss 5.4 points.
- **Clean accuracy alone misses regressions.** Truncating each case's context from eight
  passages to four leaves clean accuracy unchanged, but the failure operators block the change
  in 12 of 21 cells. A real three-month Wikipedia update passes all 21.
- **Model rankings depend on how conflict is scored**, so the paper reports per-operator results
  rather than a single leaderboard.

Benchmark quality: 74.8% of generated questions pass automatic validation; a human audit of a
50-question sample accepts 84% (95% CI 71.5–91.7%) and finds 96% of sampled failure cases valid.

## Reproduce the paper

Run everything from this folder; the platform is installed from the repo root (`make setup`).
All run data is committed, so every table and figure can be rebuilt **without model access**:

```bash
cd papers/bigdata2026-ragfailbench
make tables        # paper_tables.py, paper_stats.py, audit_tables.py, stability + validation reports
make paper         # rebuild the PDF (tectonic)
```

| Paper | File |
|---|---|
| Construction funnel (Table IV) | [`reports/pilot_stability/stability_report.md`](reports/pilot_stability/stability_report.md), [`validation_contribution.md`](reports/pilot_stability/validation_contribution.md) |
| Human audit (Table V) | [`reports/pilot_stability/paper/tables_audit.md`](reports/pilot_stability/paper/tables_audit.md) |
| Conflict scoring sensitivity (Table VI), CIs, McNemar | [`reports/pilot_stability/paper/tables_ci.md`](reports/pilot_stability/paper/tables_ci.md) |
| Main results and conflict outcomes (Tables VII–VIII), Fig. 2 | [`reports/pilot_stability/paper/tables.md`](reports/pilot_stability/paper/tables.md) |
| Regression gates | [`reports/regression/`](reports/regression/) |
| All tables as LaTeX + PDF | [`reports/pilot_stability/paper/revision_tables.pdf`](reports/pilot_stability/paper/revision_tables.pdf) |

Re-running the pipeline itself (needs model endpoints in the repo-root `.env`, see
[`docs/models.md`](../../docs/models.md)):

```bash
C=configs/stability/pilot_stability_s42.yaml
RFB="../../.venv/bin/python -m ragfailbench"
$RFB generate-qa -c $C && $RFB validate -c $C && $RFB select-seeds -c $C
$RFB generate-alternates -c $C && $RFB inject-failures -c $C --judge
$RFB evaluate -c $C && $RFB report -c $C
make stability     # freeze the corpus, then three seeded M2–M4 runs (hours of LLM time)
```

## Data

| Path | Contents |
|---|---|
| `data/runs/pilot_stability_s{42,123,2026}/` | The three seeded runs: candidates, validation, clean seeds, failure cases, evaluation results |
| `data/runs/regress_b_s42/`, `regress_b_s42_topk4/` | Benchmark rebuilt from the October snapshot, and the four-passage run |
| `data/runs/<run>/6_final/evaluation_results.jsonl` | One row per model × item: prediction, exact match, F1, judge verdict, abstention, conflict outcome |
| `data/runs/<run>/6_final/failures/*.jsonl` | Failure cases by operator, with verification metadata |
| `reviews/audit_v2/` | Human-audit sample, labeling guide and labels |
| `reviews/judge_review_v1/` | Human check of the correctness judge (κ = 0.72) |
| `configs/` | `pilot.yaml`, the three stability configs, and the regression configs |
| `scripts/` | Paper tables, statistics, audit sampling |
| `notes/working_draft.md` | Early working draft (superseded by `paper/`) |

Corpus: 768 English Wikipedia pages (12,366 chunks), snapshots of 2026-08-01 and 2026-10-28
with page revision ids recorded.

## Limitations

- The model reads fixed contexts; no retriever is run, and retrieval metrics (Recall@k, MRR,
  nDCG) are out of scope. The four-passage experiment truncates contexts.
- English, single-hop Wikipedia questions only; other document stores are not yet evaluated.
- The human audit is a 50-question sample labeled by one annotator.
- A rule rejecting multi-part questions was added after the paper's runs and applied as a
  filter (`ragfailbench filter-seeds`), leaving 184–189 questions per run.
- Conflict is scored leniently (correct value, both values, or an acknowledged conflict); stricter
  scores are in the paper's Table VI.

## Citation

```bibtex
@inproceedings{bi2026ragfailbench,
  title     = {{RAGFailBench}: Automated Construction and Controllable Failure-Injection
               Benchmarking for Retrieval-Augmented Generation},
  author    = {Bi, Taixing},
  booktitle = {Proceedings of the IEEE International Conference on Big Data (BigData)},
  year      = {2026}
}
```
