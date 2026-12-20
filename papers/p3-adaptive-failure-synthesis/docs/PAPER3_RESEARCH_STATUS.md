# Paper 3 — Research status (2026-12-19, updated for D112)

**D112 (current):** the approved CPU-only re-analysis is complete; the manuscript is not yet revised. Start with
[PAPER3_D112_REANALYSIS_REPORT.md](PAPER3_D112_REANALYSIS_REPORT.md), then
[PAPER3_FACTUAL_CORRECTIONS.md](PAPER3_FACTUAL_CORRECTIONS.md) and
[PAPER3_D112_MANUSCRIPT_RECOMMENDATIONS.md](PAPER3_D112_MANUSCRIPT_RECOMMENDATIONS.md). The registered endpoint is
unchanged. The headline split, now within operators, is: validity +4.9, effectiveness +1.8, which is inconclusive.
The pooled effectiveness "loss" is an operator-composition artifact, and the "almost no effect signal" claim is
withdrawn. Appendix G is drawn. **Stopped for author review of the new results.**


**Current stage:** D110 draft accepted as the master manuscript. The D111 review package is complete: simulated
review, objections, stress test, revision plan, abstract variants, case-sampling plan and annotation package. Two
Critical post hoc issues (O1 operator pooling, O2 normalized advantages) and several factual corrections are
identified; nothing has been applied to the manuscript yet. **Stopped for author approval.** Human annotation is not
approved and has not started.

Review package: [PAPER3_REVISION_PLAN.md](PAPER3_REVISION_PLAN.md) (start here),
[PAPER3_REVIEWER_OBJECTIONS.md](PAPER3_REVIEWER_OBJECTIONS.md), [PAPER3_CLAIM_STRESS_TEST.md](PAPER3_CLAIM_STRESS_TEST.md),
[PAPER3_SIMULATED_PEER_REVIEW.md](PAPER3_SIMULATED_PEER_REVIEW.md), [PAPER3_ABSTRACT_VARIANTS.md](PAPER3_ABSTRACT_VARIANTS.md),
[PAPER3_REPRESENTATIVE_CASE_SAMPLING_PLAN.md](PAPER3_REPRESENTATIVE_CASE_SAMPLING_PLAN.md),
[PAPER3_UNDERGRADUATE_ANNOTATION_PACKAGE.md](PAPER3_UNDERGRADUATE_ANNOTATION_PACKAGE.md).

## D110: first full manuscript draft

| Deliverable | Where |
|---|---|
| LaTeX source (title, abstract, §1–§13, ethics statement, appendices A–K) | `paper/main.tex`, `paper/sections/` |
| Compiled PDF (28 pages) | `paper/main.pdf`; build with `make manuscript` |
| Verified bibliography (53 cited entries) | `paper/references.bib`; `reports/paper3/manuscript_bib_verification.json` |
| Reproducible figures and tables | `scripts/paper3_figures.py` → `reports/paper3/figures/`, `reports/paper3/tables/` (`*_tabular.tex` added) |
| Claim-to-evidence audit | `scripts/paper3_manuscript_audit.py` → [PAPER3_MANUSCRIPT_CLAIM_AUDIT.md](PAPER3_MANUSCRIPT_CLAIM_AUDIT.md), `reports/paper3/manuscript_audit.json` |
| Submission-readiness checklist and remaining limitations | [PAPER3_SUBMISSION_READINESS.md](PAPER3_SUBMISSION_READINESS.md) |

## D109: repositioning (author's approval)

- **Working title:** "What Does Reinforcement Learning Learn in RAG Failure Generation? Disentangling Validity and
  Behavioral Effectiveness".
- **Primary contribution:** the empirical decomposition of what RL improves, organized around six distinctions:
  - format compliance;
  - rule compliance;
  - semantic validity;
  - conditional effectiveness;
  - reward-signal learnability;
  - cross-Evaluator reproducibility.
- The +19.9 pp gain is "automated validity" throughout and is never presented as semantic validity.

| Deliverable | Where |
|---|---|
| Updated outline, contributions, three prepared interpretations | [PAPER3_MANUSCRIPT_OUTLINE.md](PAPER3_MANUSCRIPT_OUTLINE.md) |
| Full-text verification (10 closest works) and citation graph (6 seeds, ≈ 660 records, 24 new works) | [PAPER3_LITERATURE_FULLTEXT_D109.md](PAPER3_LITERATURE_FULLTEXT_D109.md); review addendum; 156-entry BibTeX, all verified |
| Updated related-work matrix and novelty assessment | [PAPER3_RELATED_WORK_MATRIX.md](PAPER3_RELATED_WORK_MATRIX.md), [PAPER3_NOVELTY_ASSESSMENT.md](PAPER3_NOVELTY_ASSESSMENT.md) |
| Validity-first annotation protocol: reduced option, validity-only alternative, precision / time / cost comparison | [PAPER3_HUMAN_ANNOTATION_PROPOSAL.md](PAPER3_HUMAN_ANNOTATION_PROPOSAL.md); `annotation_power.json` → `d109_validity_first` |
| Updated claim matrix | [PAPER3_CLAIM_EVIDENCE_MATRIX.md](PAPER3_CLAIM_EVIDENCE_MATRIX.md) (rows 1.10, 1.11) |
| Updated figures and captions | Figure 2 (both decompositions, relabelled), new Figure 3 (stages per operator), [PAPER3_FIGURE_REVIEW.md](PAPER3_FIGURE_REVIEW.md) |

## D108 deliverables

| Deliverable | Where |
|---|---|
| Verified literature review (132 works; 10 topics) | [PAPER3_LITERATURE_REVIEW.md](PAPER3_LITERATURE_REVIEW.md) |
| Related-work matrix | [PAPER3_RELATED_WORK_MATRIX.md](PAPER3_RELATED_WORK_MATRIX.md) |
| Novelty assessment and contribution wording | [PAPER3_NOVELTY_ASSESSMENT.md](PAPER3_NOVELTY_ASSESSMENT.md) |
| Verified BibTeX + metadata check | [paper3_references.bib](paper3_references.bib); `scripts/paper3_verify_bib.py` → `reports/paper3/bib_verification.json` |
| Human annotation design (revised; not started) | [PAPER3_HUMAN_ANNOTATION_PROPOSAL.md](PAPER3_HUMAN_ANNOTATION_PROPOSAL.md), [PAPER3_ANNOTATOR_INSTRUCTIONS.md](PAPER3_ANNOTATOR_INSTRUCTIONS.md); power: `scripts/paper3_annotation_power.py` → `reports/paper3/annotation_power.json` |
| Figure review package | [PAPER3_FIGURE_REVIEW.md](PAPER3_FIGURE_REVIEW.md); new headline Figure 3a `fig3_decomposition_summary` |
| New post-hoc analyses | validity by stage (format / rules / judges) and SHN strict-metric sensitivity, in `reports/paper3/decomposition.json`; registry now 170 claims |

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
2. **Literature review and novelty assessment:** review the verified review and the recommended contribution
   wording (novelty assessment §4–5). A citation-graph follow-up before submission is recommended.
3. **Human annotation (D109):** the validity-first protocol is ready. Recommended: the validity-only option (606 items,
   ≈ 38 person-hours, ≈ $950–1,700). The reduced two-task option (412 + 120 items, ≈ 31 person-hours) is precise
   enough only if the automated labels are nearly right. The D108 "reduced" design is not adequate. Execution needs
   separate approval of the option, the annotators, the budget and the frozen seed. Nothing is collected before
   that.
4. **S3 retention:** all artifacts are retained (approved). Any clean-up after acceptance needs a separate decision.

**Resolved in D107:**
- title and narrative;
- the main / appendix split (bandit study in an appendix);
- the CPU-only work;
- the "Claude Sonnet 5.5" docstring and the "137 reads" record items (corrections 9 and 2).

Nothing in this list starts automatically.
