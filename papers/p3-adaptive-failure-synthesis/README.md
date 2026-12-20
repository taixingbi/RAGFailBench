# Paper 3 — Adaptive failure data synthesis (active)

**Working title (D109, 2026-12-19):** What Does Reinforcement Learning Learn in RAG Failure Generation? Disentangling
Validity and Behavioral Effectiveness. (D107 title, superseded: "Learning to Generate RAG Failures: Validity Gains and
Behavioral Effectiveness Limits of Reinforcement Learning".) The folder name keeps the earlier working title ("adaptive failure
synthesis", contextual bandits + RL); the bandit study is now an appendix. Venue TBD. Internal ID **Paper 3** (new on 2026-12-06), with its own phase
numbers: write them as `Paper 3 / P0`, `Paper 3 / P1`, and so on.

**Re-analysis (D112, 2026-12-19):**
- What it is: a post hoc, CPU-only re-analysis after the D111 review.
- Headline split, now within operators: validity +4.9 pp [2.7, 7.2], effectiveness +1.8 pp [−0.4, 4.1].
- Withdrawn: the pooled effectiveness "loss" (an operator-composition artifact) and the "almost no effect signal"
  learnability claim (normalized effect share 13–17%).
- Appendix G cases drawn.
- Documents: [docs/PAPER3_D112_REANALYSIS_REPORT.md](docs/PAPER3_D112_REANALYSIS_REPORT.md) (`make reanalysis`).
- Manuscript revision awaits the author's review.

**Manuscript (D110, 2026-12-19):** first full draft in [`paper/`](paper/) (`make manuscript`); checklist in
[docs/PAPER3_SUBMISSION_READINESS.md](docs/PAPER3_SUBMISSION_READINESS.md). Awaiting the author's review.

**Status:** RL direction (GRPO-based failure injection).
- **`Paper 3 / RL-P3a` complete (2026-12-07): pre-registered gate NO-GO** (GRPO beat the optimised
  prompt, not best-of-8). See [docs/rl/RL_P3A_REPORT.md](docs/rl/RL_P3A_REPORT.md).
- **`Paper 3 / RL-P3b` complete (2026-12-07): pre-registered primary supported.**
  - On 115 fresh pages with independent judges and retrievers, GRPO best-of-4 beats original
    best-of-8: 44.5% vs. 38.6% VE, +5.9 pp, CI [+2.6, +9.2].
  - One GRPO seed.
  - See [docs/rl/RL_P3B_REPORT.md](docs/rl/RL_P3B_REPORT.md).
- **`Paper 3 / RL-P4a` complete (2026-12-07): gate G-P4a PASS** (three independent GRPO seeds).
  - Every seed's best-of-4 beats original best-of-8 (46.4 / 45.0 / 44.9% vs. 38.6% VE); seed mean
    +6.8 pp, seed + page CI [+3.6, +9.9]; seed SD 0.9 pp; 19–26% lower cost per output.
  - Three seeds, one domain, development-stage replication set: not a generalisation claim.
  - See [docs/rl/RL_P4A_REPORT.md](docs/rl/RL_P4A_REPORT.md). Waiting for the author's approval of
    RL-P4b (step scaling); P3.1 Bedrock quiet windows apply (D077).
- **`Paper 3 / RL-P4R` offline reward-alignment study (2026-12-08): gate G-P4R-1 FAIL; R0 stays.**
  - The two reference evaluators disagree on conflict effects (κ 0.27 / 0.37 < 0.40), so no evaluator
    configuration could be validated; stronger evaluators' gains on calibration did not replicate.
  - See [docs/rl/RL_P4R_REPORT.md](docs/rl/RL_P4R_REPORT.md). No training started; waiting for the author.
- **`Paper 3 / RL-P4R2` effectiveness-measurement investigation (2026-12-08): descriptive, awaiting the author's
  review.**
  - Three-evaluator panel (Kimi, MiniMax, Mistral Large 3).
  - Conflict "effects" are mostly hedges, position-following or abstention; content-driven misleading is 1–3%.
  - The effect term is ≤ 3% of within-group reward variance under any measurement.
  - See [docs/rl/RL_P4R2_REPORT.md](docs/rl/RL_P4R2_REPORT.md).
- **`Paper 3 / RL-P4R3` measurement and reward-structure investigation (2026-12-08, CPU only): awaiting the
  author's review and annotation.**
  - No conflict metric is reliable across evaluators.
  - Training-evaluator conflict rewards pick no better than random.
  - Most outcome variance is between questions.
  - See [docs/rl/RL_P4R3_PROTOCOL.md](docs/rl/RL_P4R3_PROTOCOL.md).
- **Paper 3 manuscript preparation (2026-12-19, CPU, $0; D107): title, four-finding narrative and appendix split
  approved.**
  - Done: the decomposition artifact, the claim registry (139 checks), Figures 1–7 and Tables 2–6, the ten
    documentation corrections, the human-annotation proposal (not started) and the final outline.
  - Awaiting the author's review before drafting.
  - See [docs/PAPER3_MANUSCRIPT_OUTLINE.md](docs/PAPER3_MANUSCRIPT_OUTLINE.md) and
    [docs/PAPER3_RESEARCH_STATUS.md](docs/PAPER3_RESEARCH_STATUS.md).
- **Paper 3 consolidation (2026-12-19, CPU, $0): effectiveness-focused RL closed; findings consolidated for the
  manuscript (D106).**
- **`Paper 3 / RL-P4R9` partial-evidence controlled generation experiment (run 2026-12-18, ≈ $2.17): stage 1 fails,
  no arm passes G1–G4 (every arm fails the manipulation check; A4 alone clears the ΔXR2 gate, +0.059). Inconclusive
  under the frozen rules; no human sheet, no stage 2. Effectiveness-focused RL under the current configuration ends.**
  - See [docs/rl/RL_P4R9_RESULTS.md](docs/rl/RL_P4R9_RESULTS.md) and [docs/rl/RL_P4R9_PROTOCOL.md](docs/rl/RL_P4R9_PROTOCOL.md).
- **`Paper 3 / RL-P4R8` candidate strategy and reward learnability (2026-12-13, offline, $0): validity dominates the
  signal; held-out effectiveness headroom is small (+0.02 conflict, +0.04 partial). No conflict effectiveness RL
  recommended; a partial-only controlled generation experiment is proposed, not run.**
  - See [docs/rl/RL_P4R8_REPORT.md](docs/rl/RL_P4R8_REPORT.md) and
    [docs/rl/CONTROLLED_GENERATION_EXPERIMENT_PLAN.md](docs/rl/CONTROLLED_GENERATION_EXPERIMENT_PLAN.md).
- **`Paper 3 / RL-P4R7` matcher v4, candidate R1 and confirmation validation (2026-12-13): evaluated on
  AI-assisted labels; v4 not validated (partial misses M1), R1 shows no ranking or best-of-N gain, no GRPO pilot.**
  - Results and exploratory analyses: [docs/rl/RL_P4R7_REPORT.md](docs/rl/RL_P4R7_REPORT.md).
  - Matcher v4: operator-specific (conflict from v2 without v3's descriptive rule; partial from v3 with
    question-aware under-specification). Development results only.
  - Candidate R1 specified (not adopted); fresh validation on the confirmation set pre-registered, not run.
  - See [docs/rl/MATCHER_V4_DESIGN.md](docs/rl/MATCHER_V4_DESIGN.md),
    [docs/rl/R1_CANDIDATE_SPEC.md](docs/rl/R1_CANDIDATE_SPEC.md) and
    [docs/rl/RL_P4R7_VALIDATION_PROTOCOL.md](docs/rl/RL_P4R7_VALIDATION_PROTOCOL.md).
- **`Paper 3 / RL-P4R6` validation of matcher v3 (2026-12-13, CPU only): reviewed; reference labels AI-drafted and
  author-accepted, not independent human annotation.**
  - 80 evaluator replies from C outside the reviewed cases; labels AI-drafted and accepted unchanged by the author (a
    deviation from the registered blind human labels).
  - v3's partial `under_specified` category is supported (15 / 16 where v2 and v3 disagree); on conflict replies v3
    adds nothing measurable and its `descriptive_hit` rule mislabels misled replies. Nothing adopted.
  - See [docs/rl/RL_P4R6_REPORT.md](docs/rl/RL_P4R6_REPORT.md) and [the protocol](docs/rl/RL_P4R6_PROTOCOL.md).
- **`Paper 3 / RL-P4R5` offline reward ablation (2026-12-13, CPU only): reviewed; matcher v3 validation in RL-P4R6.**
  - Neutral `type_correctness` removes the duplicate-reward artefact without changing ranking quality.
  - Revised preservation / diversity are near-constant on near-copy candidates.
  - Matcher v3 and the revised taxonomies are candidates; the v3 effect's gain on C does not replicate on V.
  - See [docs/rl/RL_P4R5_REPORT.md](docs/rl/RL_P4R5_REPORT.md). The 19-case review and audits are in
    [docs/rl/RL_P4R4_AUDITS.md](docs/rl/RL_P4R4_AUDITS.md).
- **`Paper 3 / RL-P4R4` candidate diversity and learnability (2026-12-08, CPU only): reviewed (19 cases annotated).**
  - GRPO did not reduce candidate diversity. Valid candidates differ mainly in the alternate chosen.
  - Evaluators share less than half of the ranking-relevant signal, and a strong evaluator's choice transfers only a few
    points to the others.
  - Question-level susceptibility is stable for a given evaluator but differs between evaluators.
  - The closed-book probe ran ($0.32, D090). On C, prior knowledge does not meet the pre-specified criterion for
    explaining resistance (V exploratory: two evaluators do). A controlled diversity experiment is
    planned but not approved.
  - See [docs/rl/RL_P4R4_PROTOCOL.md](docs/rl/RL_P4R4_PROTOCOL.md).
- Spent so far: ≈ $47.67 (RL-P3a $12.65 of $55; RL-P3b $5.01 of $10; RL-P4a $20.52 of $26; RL-P4R $4.57
  of $8; RL-P4R2 $0.62 of $5; RL-P4R3 closed-book $0.32 of $1.50; RL-P4 cap $80). No instance running. Remaining AWS: S3 bucket (RL-P3a adapters and 15 RL-P4a checkpoint adapters),
  IAM role / profile, security group, log group, budget.

**Goal:** improve the validity, diversity, realism and cost efficiency of synthetic RAG failure
data, by choosing among frozen hosted LLMs and synthesis strategies with contextual bandits. LLM
training (GRPO) is an optional final phase that needs separate approval.

Builds on Paper 1 (RAGFailBench, [`../bigdata2026-ragfailbench/`](../bigdata2026-ragfailbench/)),
whose artifacts are read only and never modified. It reuses the platform (`src/ragfailbench/`) and
the RL fundamentals of Paper 2 ([`../p21-rl-robust-rag/`](../p21-rl-robust-rag/)). Hosted models
are called through AWS Bedrock, with
[taixingbi/bedrock-runtime](https://github.com/taixingbi/bedrock-runtime) as the preferred
invocation layer.

## Terminology (from 2026-12-19, D105)

| Component | Role |
|---|---|
| **Generator** | generates the synthetic failure evidence (Qwen2.5-7B-Instruct, base or GRPO-trained) |
| **Evaluator** | answers the question from the supplied evidence; its observable answering behaviour is what failure *effectiveness* measures. Not necessarily an LLM-as-a-judge. Training evaluator: gemma-3-4b; held-out evaluator: Llama 3.3 70B (RL-P2 to RL-P4a); evaluator panel from RL-P4R2: Kimi K2.5, MiniMax M2.5, Mistral Large 3 |
| **Validity judge** | decides whether the evidence meets the operator's validity requirements (training: deepseek + gpt-oss; held-out: mistral-large-3 + glm-4.7) |
| **Answer matcher** | classifies evaluator responses against the reference answers and the behavioural categories (matchers v2 / v3 / v4 / registered) |
| **Reward function** | combines validity, effect and the other signals into the scalar GRPO reward (R0; R1 was a candidate) |

- "Evaluation models" means the whole held-out set (judges, retrievers, evaluators); "evaluator" alone means the
  answering model.
- Documents, code and data before D105 say **reader** for the evaluator. Phase records that are frozen (protocols,
  pre-registered plans, specifications, annotation instruments, hash-frozen code, data, reports and decision-log
  entries) keep that word; on-disk keys such as `reader`, `reader_model` and `reader_failures_total` are unchanged.
  See [../../docs/TERMINOLOGY_MIGRATION_REPORT.md](../../docs/TERMINOLOGY_MIGRATION_REPORT.md).

## Documents

| Document | Contents |
|---|---|
| [docs/rl/](docs/rl/) | **RL direction (current):** research plan, literature, gap analysis, prompt inventory, reward, GRPO training, AWS architecture, costs, protocol, roadmap |
| [docs/RESEARCH_PLAN.md](docs/RESEARCH_PLAN.md) | objective, hypotheses, P0 findings, phases and gates, implementation roadmap, risks |
| [docs/LITERATURE_REVIEW.md](docs/LITERATURE_REVIEW.md) | related work, with verification status per source |
| [docs/GAP_ANALYSIS.md](docs/GAP_ANALYSIS.md) | gap and novelty analysis, recommendation |
| [docs/COMPONENT_INVENTORY.md](docs/COMPONENT_INVENTORY.md) | reusable platform, Paper 2 and `bedrock-runtime` components; reuse rules for Paper 1 artifacts |
| [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md) | data sources, synthesis engine, generator pool, verification, controller, downstream evaluation, code placement |
| [docs/EXPERIMENT_PROTOCOL.md](docs/EXPERIMENT_PROTOCOL.md) | hypotheses and decision rules, baselines B00–B07, splits, metrics, statistics, logging, `Paper 3 / P1` regression |
| [docs/REWARD_DESIGN.md](docs/REWARD_DESIGN.md) | validity-gated reward, variants, reward-hacking controls, sensitivity |
| [docs/COST_ESTIMATE.md](docs/COST_ESTIMATE.md) | prices, Paper 1 costs, the ≤ $20 pilot, budget controls |
| [docs/BEDROCK_RUNTIME_REVIEW.md](docs/BEDROCK_RUNTIME_REVIEW.md) | review of the private `bedrock-runtime` repository; integration options |
| [docs/P1_REPORT.md](docs/P1_REPORT.md) | P1 results: integration, tests, regression check, cost, limitations, Gate 1 status |
| [docs/P2_REPORT.md](docs/P2_REPORT.md) | P2 results: verifier calibration, screening, complementarity, costs, limitations, options |
| [docs/AUDIT_GUIDELINES.md](docs/AUDIT_GUIDELINES.md) | guidelines for the blinded P2 human audit |
| [docs/DECISION_LOG.md](docs/DECISION_LOG.md) | decisions with dates and reasons; open ones are marked "awaiting author" |
| [docs/PAPER3_RESEARCH_STATUS.md](docs/PAPER3_RESEARCH_STATUS.md) | **manuscript stage:** status, deliverables, open decisions |
| [docs/PAPER3_LITERATURE_REVIEW.md](docs/PAPER3_LITERATURE_REVIEW.md), [PAPER3_RELATED_WORK_MATRIX.md](docs/PAPER3_RELATED_WORK_MATRIX.md), [PAPER3_NOVELTY_ASSESSMENT.md](docs/PAPER3_NOVELTY_ASSESSMENT.md), [paper3_references.bib](docs/paper3_references.bib) | verified literature review (D108), related-work matrix, novelty assessment, BibTeX |
| [docs/PAPER3_FIGURE_REVIEW.md](docs/PAPER3_FIGURE_REVIEW.md), [PAPER3_ANNOTATOR_INSTRUCTIONS.md](docs/PAPER3_ANNOTATOR_INSTRUCTIONS.md) | figure review package; blind annotator instructions (draft, not in use) |
| [docs/PAPER3_LITERATURE_FULLTEXT_D109.md](docs/PAPER3_LITERATURE_FULLTEXT_D109.md) | D109 full-text verification of the closest works and the citation-graph search |
| [docs/PAPER3_MANUSCRIPT_OUTLINE.md](docs/PAPER3_MANUSCRIPT_OUTLINE.md) | final outline, figure and table placement |
| [docs/PAPER3_CLAIM_EVIDENCE_MATRIX.md](docs/PAPER3_CLAIM_EVIDENCE_MATRIX.md) | every manuscript claim → artifact, CI, status; registry `scripts/paper3_claims.py` |
| [docs/PAPER3_RESEARCH_CONSOLIDATION.md](docs/PAPER3_RESEARCH_CONSOLIDATION.md), [PAPER3_LIMITATIONS.md](docs/PAPER3_LIMITATIONS.md), [PAPER3_FIGURE_TABLE_PLAN.md](docs/PAPER3_FIGURE_TABLE_PLAN.md), [PAPER3_DOC_CORRECTIONS.md](docs/PAPER3_DOC_CORRECTIONS.md), [PAPER3_HUMAN_ANNOTATION_PROPOSAL.md](docs/PAPER3_HUMAN_ANNOTATION_PROPOSAL.md) | narrative and costs; limitations and gaps; figures; correction report; human-annotation proposal |

## Layout

| Path | Contents |
|---|---|
| `configs/` | `bedrock_prices_us-east-1_2026-12-06.json` (Price List snapshot); run configs follow in `Paper 3 / P1` |
| `scripts/p0_audit.py` | offline audit of Paper 1 logs and pilot cost model (`make p0-audit`, about 2 s, $0) |
| `scripts/p1_regression.py` | regression check: `make p1-select`, `make p1-dry-run`, `make p1-report` (offline); `make p1-regression-PAID` |
| `data/cost_ledger.jsonl` | every paid call up to RL-P4a: tokens, USD, phase, run. **Frozen** (D079; sha256 pinned by `tests/test_ledger.py`) |
| `data/ledger/<phase>.jsonl` | every paid call from RL-P4R on, one file per phase (`.jsonl.gz` once closed). Budget guards write the open phase file and read all ledgers. `python scripts/ledger.py totals / merge / close` |
| `data/regression/` | 50 regression items with hash manifest; run outputs |
| `scripts/p2_screening.py` | P2: `make p2-select`, `p2-dry-run`, `p2-analyze`, `p2-audit-sheet` (offline); `p2-calibrate-PAID`, `p2-screen-PAID` |
| `training/` | RL training code (GRPO, SFT, best-of-N generation, GEPA-style prompt optimisation, reward bridge); GPU stack pinned in `requirements-rl-train.txt` (AWS only) |
| `configs/rl/` | pilot configs (pinned model revisions, explicit GRPO settings, budget caps) |
| `data/rl/` | RL train / dev splits with isolation manifest; adversarial semantic-leak cases |
| `infra/aws.env` | AWS settings for the shared tooling in `../../infra/aws/` (dry-run by default) |
| `data/p2/` | P2 inputs (manifest), runs (units, raw logs), blinded audit sheet + key |
| `reports/p2/` | P2 analysis (`p2_summary.json`, yield / cost tables, strict and lenient) |
| `reports/p1/` | regression comparison (`regression_summary.json`, per-item labels, token pairs) |
| `reports/p0/` | audit outputs: call stats, validation by stratum, failure verification, pilot cost model, summary |
| `data/` | Paper 3 outputs only; Paper 1 inputs are copied here with a hash manifest, never written in place |
| `reviews/`, `paper/`, `notes/` | as in the other papers |

## Rules (in addition to the root [CLAUDE.md](../../CLAUDE.md))

- Ask for approval before any paid Bedrock call; the proposed budget for the first paid pilot is $20 or less.
- Keep LLM weights frozen until `Paper 3 / P5` is approved separately.
- Choose models, prompts and policies on dev data only, and keep the final evaluation data apart.
