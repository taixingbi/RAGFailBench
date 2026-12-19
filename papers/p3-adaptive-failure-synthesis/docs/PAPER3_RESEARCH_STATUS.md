# Paper 3 — Research status (2026-12-19, updated for D107)

**Current stage:** manuscript preparation, CPU only. The author approved the title, the four-finding narrative and
the main / appendix split (D107). The CPU-only analysis, the corrections and the figure and table scripts are
complete. **Stopped for author review before drafting the full manuscript.**

## Closed

**Effectiveness-focused RL under the current generator, evaluator and reward configuration.**
- RL-P4R9 is accepted as inconclusive (D104).
- Not to be started:
  - RL-P4R10;
  - further matcher development;
  - reward optimisation;
  - RL-P4R9 stage-2 evaluation;
  - GRPO training.

| Line of work | Final state | Decision |
|---|---|---|
| Bandit routing over frozen generators (P0–P2) | Gate 2 not met; paused since D038 | D036, D038 |
| GRPO for valid failure evidence (RL-P2 → RL-P4a) | **G-P4a PASS** (3 seeds, +6.78 pp VE [3.61, 9.95]) | D075 |
| Effect-reward alignment (RL-P4R → RL-P4R6) | G-P4R-1 FAIL; offline analyses complete; nothing adopted | D082–D095 |
| Matcher v4 + reward R1 confirmation (RL-P4R7) | v4 not validated (AI-assisted labels); R1 no gain (conflict), inconclusive (partial); matcher work stopped | D099 |
| Offline learnability analysis (RL-P4R8) | no frozen decision row applied; controlled generation proposed | D101 |
| Partial-evidence controlled generation (RL-P4R9) | stage 1 failed G1–G4 → **inconclusive**; stage 2 sealed | D104 |

## Frozen and protected

- **Budget:** the **$18 RL-P4e allocation** is untouched. The RL-P4 envelope has ≈ $50.12 left, including the $18.
- **RL-P4R9 stage-2 outputs** (all four arms) are sealed in S3 under `p3rl/runs/rl_p4r9/gen_sealed/` and have never
  been downloaded or opened.
- **Hash-frozen code:**
  - the RL-P4R6 / RL-P4R7 freezes (9 files, including `training/reader_effect.py`);
  - the RL-P4R9 templates and manifest.
- **Records kept as written:** registered protocols, sealed keys, annotation sheets, all data and report artifacts.
- **Paper 1** is frozen.

## Annotation status

- **There are no independent human labels in Paper 3.**
  - RL-P4R6 and RL-P4R7 labels are AI-assisted and author-accepted.
  - The RL-P4R9 human gate was not reached.
- A proposal for an independent study is written:
  [PAPER3_HUMAN_ANNOTATION_PROPOSAL.md](PAPER3_HUMAN_ANNOTATION_PROPOSAL.md). It covers sampling, blinding,
  dimensions, sample size, inter-annotator agreement and acceptance criteria.
- **Not started:** it needs separate approval.

## Compute and cost

**Paper 3 spending ≈ $51.5:**

| Item | Cost |
|---|---|
| Ledgers | $51.06 |
| RL-P4R9 GPU (not ledgered) | ≈ $0.47 |

- **AWS:** no running instances or alarms (RL-P4R9 teardown: 0 left). AWS work uses the `research-admin` role; this
  Mac's default AWS profile is the account root and is not used.
- **S3:** 14.33 GB current plus 5.86 GB noncurrent (the noncurrent versions expire ≈ 2027-01-06); ≈ $0.46 per month
  now, ≈ $0.33 later. No deletion has been made; retention recommendation in
  [PAPER3_RESEARCH_CONSOLIDATION.md §6](PAPER3_RESEARCH_CONSOLIDATION.md).
- **Coordination:** no Bedrock call is planned. P3.1 has a no-call window Mon 2026-12-21 00:05 to Tue 00:30 ET.

## Manuscript-preparation deliverables (D107)

| Deliverable | Where |
|---|---|
| Reproducible decomposition (validity / effectiveness given validity; reward signal) | `scripts/paper3_decomposition.py` → `reports/paper3/decomposition.json`. Reproduces the registered headlines exactly; byte-identical under Python 3.11 and 3.12 |
| Numerical claim registry and verifier | `scripts/paper3_claims.py` → `reports/paper3/claims_check.json`: 139 checks, 0 failures |
| Figures 1–7 (PDF + PNG + data CSV) and Tables 2–6 (Markdown + LaTeX) | `scripts/paper3_figures.py` → `reports/paper3/figures/`, `reports/paper3/tables/`; palette CVD check passes |
| Tests | `tests/test_paper3_manuscript.py` (15 tests) |
| Updated claim-to-evidence matrix | [PAPER3_CLAIM_EVIDENCE_MATRIX.md](PAPER3_CLAIM_EVIDENCE_MATRIX.md) |
| Documentation correction report (the ten corrections) | [PAPER3_DOC_CORRECTIONS.md](PAPER3_DOC_CORRECTIONS.md) |
| Independent human-annotation proposal | [PAPER3_HUMAN_ANNOTATION_PROPOSAL.md](PAPER3_HUMAN_ANNOTATION_PROPOSAL.md) |
| Final manuscript outline, with figure placement | [PAPER3_MANUSCRIPT_OUTLINE.md](PAPER3_MANUSCRIPT_OUTLINE.md) |
| Remaining limitations and evidence gaps | [PAPER3_LIMITATIONS.md](PAPER3_LIMITATIONS.md) §7 |

## Consolidation deliverables (D106)

| Document | Purpose |
|---|---|
| [PAPER3_RESEARCH_CONSOLIDATION.md](PAPER3_RESEARCH_CONSOLIDATION.md) | narrative, claim verdicts, contributions, costs, S3, reproducibility audit |
| [PAPER3_CLAIM_EVIDENCE_MATRIX.md](PAPER3_CLAIM_EVIDENCE_MATRIX.md) | claim → artifact, n, effect, CI, status, wording |
| [PAPER3_MANUSCRIPT_REVISION_PLAN.md](PAPER3_MANUSCRIPT_REVISION_PLAN.md) | title options, structure, contributions, appendices |
| [PAPER3_LIMITATIONS.md](PAPER3_LIMITATIONS.md) | limitations and negative findings |
| [PAPER3_FIGURE_TABLE_PLAN.md](PAPER3_FIGURE_TABLE_PLAN.md) | figures and tables with source artifacts |

## Waiting for the author

1. **Review** the outline, the figures (`reports/paper3/figures/*.png`) and the placement recommendation. Only then
   is the full manuscript drafted.
2. **Literature review:** completion and verification before §2 and any novelty wording.
3. **Human annotation:** approve, change or decline the proposal. If declined, the manuscript reports the
   limitation as written.
4. **S3 retention:** all artifacts are retained (approved). Any clean-up after acceptance needs a separate decision.

**Resolved in D107:**
- title and narrative;
- the main / appendix split (bandit study in an appendix);
- the CPU-only work;
- the "Claude Sonnet 5.5" docstring and the "137 reads" record items (corrections 9 and 2).

Nothing in this list starts automatically.
