# Paper 3 — Research plan: adaptive failure data synthesis

> **Superseded on 2026-12-06 (D038):** Paper 3 now pursues GRPO-based failure injection; see
> [rl/RESEARCH_PLAN.md](rl/RESEARCH_PLAN.md). This plan and its phases P0–P2 are kept as the record
> of the bandit direction.

**Status (2026-12-06):** Gate 0 approved (D025); P1 complete ([P1_REPORT.md](P1_REPORT.md)).
**`Paper 3 / P2` complete** ([P2_REPORT.md](P2_REPORT.md)).
- **Gate 2 is not met** (no practically meaningful complementarity) and verifier reliability is
  only partly established, so the contextual bandit is not started (D036). Waiting for the
  author's decision.
- Spend: $1.41 of the $20 cumulative cap.

**Identifiers:** Paper 1 = RAGFailBench (IEEE BigData 2026, formerly "Paper 2.0"); Paper 2 = RL
for robust RAG answers (formerly "Paper 2.1", paused). Phases here are Paper 3's own; write them
qualified, e.g. `Paper 3 / P1`.

## P0 deliverables

| # | Deliverable | Document |
|---|---|---|
| 1 | Research plan | this file |
| 2 | Literature review | [LITERATURE_REVIEW.md](LITERATURE_REVIEW.md) |
| 3 | Gap and novelty analysis, recommendation | [GAP_ANALYSIS.md](GAP_ANALYSIS.md) |
| 4 | Existing component inventory (+ offline audit of Paper 1 logs) | [COMPONENT_INVENTORY.md](COMPONENT_INVENTORY.md), `reports/p0/` |
| 5 | Proposed system architecture | [ARCHITECTURE.md](ARCHITECTURE.md) |
| 6 | Research hypotheses | §3 here; tests in [EXPERIMENT_PROTOCOL.md](EXPERIMENT_PROTOCOL.md) §1 |
| 7 | Experimental protocol | [EXPERIMENT_PROTOCOL.md](EXPERIMENT_PROTOCOL.md) |
| 8 | Baseline definitions | [EXPERIMENT_PROTOCOL.md](EXPERIMENT_PROTOCOL.md) §2 |
| 9 | Reward design | [REWARD_DESIGN.md](REWARD_DESIGN.md) |
| 10 | Dataset and evaluation strategy | [EXPERIMENT_PROTOCOL.md](EXPERIMENT_PROTOCOL.md) §3–6 |
| 11 | Statistical analysis plan | [EXPERIMENT_PROTOCOL.md](EXPERIMENT_PROTOCOL.md) §7–8 |
| 12 | Cost estimates | [COST_ESTIMATE.md](COST_ESTIMATE.md) |
| 13 | Implementation roadmap | §6 here |
| 14 | Risk and failure-mode analysis | §7 here |
| 15 | Approval gates | §5 and §8 here |
| P1 | Bedrock Runtime integration and regression check report | [P1_REPORT.md](P1_REPORT.md) |
| P2 | Verifier calibration and multi-model screening report | [P2_REPORT.md](P2_REPORT.md) |
| — | Bedrock Runtime review | [BEDROCK_RUNTIME_REVIEW.md](BEDROCK_RUNTIME_REVIEW.md) |
| — | Decisions | [DECISION_LOG.md](DECISION_LOG.md) |

The brief proposed lowercase files at the paper root (`research_plan.md`, …). They are placed in
`docs/` in uppercase, following the repository's existing convention (Paper 2). This is pending
the author's confirmation (D013).

## 1. Objective

Build and evaluate an adaptive, cost-efficient, generalizable framework for constructing validated
RAG **failure** evaluation datasets from an organisation's own documents. This is data-centric
work: it does not optimise RAG answer generation.

**Central question (as briefed):** can adaptive multi-model synthesis policies generate more
valid, diverse, realistic and useful RAG failure data than single-model or static multi-model
pipelines under the same budget?

**Revised working question (P0 recommendation, [GAP_ANALYSIS.md](GAP_ANALYSIS.md) §4):** under a
fixed budget **on a new corpus**, does adaptive allocation among frozen generators yield more
**independently verified** RAG failure cases, with required coverage, than the strongest single
generator and explore-then-commit static routing? Generator complementarity (H1) is the gating
empirical question.

## 2. Relationship to Papers 1 and 2

- **Paper 1:** provides the pipeline, the six deterministic operators, verification, evaluation,
  the regression gate and human audits. Its artifacts are read only; they serve as the dev
  corpus, regression items and calibration set, never as confirmatory test data.
- **Paper 2:** provides the bandit fundamentals (ε-greedy, UCB1, gradient bandit), the protocol
  lessons (tune on seeds 0–19, report on fresh seeds) and the read-only AWS pattern. Paper 2
  stays paused.
- **Independent from both:** Paper 3's plans, phases, configs, data, results and decision log.

## 3. Hypotheses (falsifiable; tests and thresholds in EXPERIMENT_PROTOCOL §1)

- **H1, complementarity:** generators differ in strengths across failure types and document
  characteristics.
- **H2, adaptive routing:** contextual-bandit routing raises valid yield or lowers cost per valid
  sample versus strong fixed routing (B03-ETC, B01).
- **H3, data utility:** adaptively generated datasets have greater downstream evaluation utility
  at matched budget and coverage.
- **H4, generalization:** the learned policy keeps its effect on unseen documents, domains and
  evaluation models.
- **H5, optional:** an RL-trained generator improves further. This is not a required outcome.

## 4. Key P0 findings that shape the design

All numbers are offline, from `reports/p0/` and the documents above.

1. **Contextual-bandit routing with cost penalties is established** (MixLLM, BaRP, LLM Bandit,
   ParetoBandit), and so is adaptive benchmark construction (AutoBencher). The method is not a
   contribution by itself. A gap remains for **validated RAG failure data** with multi-generator
   selection and a cost-per-valid-sample objective; that combination was not found.
2. **In Paper 1, five of six failure operators are deterministic.** LLMs write only the clean QA
   and the conflict alternates. **New LLM-based failure operators** are needed for generator
   choice to matter for the failure data itself. The briefed "outdated information, partial
   evidence, multi-hop" operators **do not exist yet**.
3. **Generation is about 3% of the cost of a Paper 1 run** ($0.32 of $12.1 per final
   invocation); evaluation is 96%. Verification with two judges will likely cost more than
   generation. Cost per valid sample must include verification.
4. **Validity varies strongly with context for one generator:** person and organization answers
   42%, dates 91%; hard 63%, easy 81%. Whether generators *rank differently* across these strata
   is unknown and is tested first (Gate 2).
5. **Automatic verification is lenient on the LLM-based conflict operator:** 100% automatic pass
   versus 7/9 in the human audit. Verification must be calibrated against humans before it
   becomes a reward (Gate 1).
6. **Paper 1 logs cannot evaluate routing policies offline.** They have one generator, no
   propensities, and are append-only across invocations. A **full-feedback screening** in P2
   (every generator on every dev request) makes offline replay of any bandit exact and nearly free.
7. **Static routing chosen on dev may capture most of the benefit.** Bandits are justified mainly
   for cold start on a new corpus, non-stationarity, or fine-grained context. Hence the
   explore-then-commit baseline (B03-ETC).

**Recommendation: proceed to `Paper 3 / P1` with the revised question and design.** The
alternative branch is planned: if Gate 2 fails, the paper becomes a cost- and validity-oriented
comparison of generators for RAG failure data, without the bandit.

## 5. Phases and gates

A phase starts only when its gate passes **and** the author approves. Failed gates are reported,
negative results are kept, and phases never advance automatically.

| Phase | Content | Cost | Gate at the end |
|---|---|---|---|
| **P0** | literature, gaps, design (this document set) | $0 | **G0 — novelty and feasibility established:** author accepts the revised question, positioning and design |
| **P1** | Bedrock Runtime integration (option B), unified token and cost ledger, budget guard, fail-closed verification, mocked and offline tests, 50-item regression (live calls only after approval) | ≤ $1 cap (est. $0.15) | **G1 — runtime compatibility and verification reliability:** regression criteria met (EXPERIMENT_PROTOCOL §9); verification precision ≥ 0.9 on the calibration set (Paper 1 audited items + new blinded audit), per operator where n allows |
| **P2** | B00 baseline in Paper 3's environment; full-feedback screening of 5 generators on dev; per-stratum strengths; B01 / B02 / B03 construction; new LLM operators at small scale | ≤ $10 cap (est. $4.78) | **G2 — meaningful complementarity:** H1 test and oracle gain ≥ SESOI; otherwise revise (no bandit paper) |
| **P3** | reward components, hard gate, bandits B04 / B05, offline replay on full-feedback data, reward sensitivity, exploration design | $0 (offline) | **G3 — adaptive routing evaluated against strong baselines** in replay; go / no-go for confirmatory runs |
| **P4** | confirmatory matched-budget runs on test-in and test-x, held-out panel, ablations, statistics, reward-hacking analysis, deployment feasibility, figures | costed proposal after P3 (order $70–200) | **G4 — confirmatory experiments and generalization completed** under the frozen protocol |
| **P5** | optional: SFT / LoRA / GRPO-trained generator on AWS GPU, compared with frozen-model routing at equal quality and cost (training + inference) | separate proposal | **G5 — separately justified and approved** |

## 6. Implementation roadmap (`Paper 3 / P1`, after approval)

1. **bedrock-runtime upstream (option B):**
   - `converse()` with messages, system, parameters, usage, latency, retries and typed errors;
   - profile and region; packaging;
   - `ask()` unchanged.
2. **Platform:**
   - `llm.backend: bedrock_runtime` in `LLMClient`, returning OpenAI-shaped results;
   - alias → Bedrock ID map;
   - per-call log fields (model ID, region, profile vs. base, parameters).
   - Default backend unchanged.
3. **Cost ledger and budget guard** (`budget.max_usd`, stop conditions) with the price snapshot.
4. **Fail-closed verification:** explicit `verifier_error` → reject; second judge;
   family-separation check across generator, judge and panel.
5. **Synthesis and bandit log schema;** bandit agents moved into `src/ragfailbench/rl/`
   (Paper 2 tests must still pass).
6. **Tests:**
   - stubbed Converse client (success, throttling, malformed JSON, empty output, reasoning
     blocks);
   - budget-guard tests;
   - fail-closed tests;
   - `make check-paper` must still pass.
7. **Regression kit:** item selection script with hash manifest; comparison report generator. A
   **live run only after approval.**

## 7. Risks and failure modes

| Risk | Likelihood | Effect | Mitigation |
|---|---|---|---|
| Weak complementarity (H1 fails) | medium | no case for routing | Gate 2 fallback: generator comparison paper; report the negative result |
| Static routing equals the bandit (H2 null) | medium–high | headline result null | B03-ETC comparison is still informative; cold-start and non-stationarity settings; report as a finding |
| Verification unreliable for new LLM operators | medium | invalid data rewarded | Gate 1 calibration; two judges; human audit; PPI correction |
| Reward hacking (ambiguous items, judge exploits, easy types) | medium | misleading gains | hard gate, quotas, capped difficulty, top-reward audits, R4 ablation ([REWARD_DESIGN.md](REWARD_DESIGN.md) §3) |
| Judge self-preference toward some generators | medium | biased routing | judge families disjoint from generators; per-generator judge bias check |
| Model churn (version-less IDs, legacy cut-off, price changes) | medium | irreproducible results | per-run catalog and price snapshots; exact IDs in logs; re-check before runs |
| Cost overrun from reasoning tokens | low–medium | budget breach | measure tokens on the first 20 calls; hard budget guard |
| Small effects at pilot scale | high in P2 | inconclusive | treat pilots as feasibility; power analysis from P2 variances before P4 |
| Selection on test data | low (protocol) | inflated results | frozen splits with hash manifest; confirmatory seeds reserved |
| Cross-domain corpus unavailable or license issues | medium | H4 untestable | decide test-x corpus early (D024) |
| Private dependency (bedrock-runtime) not installable in CI | certain | CI gaps | stubbed client in tests; optional dependency |
| Human audit capacity | medium | weak calibration | stratified, minimal sizes; PPI to make small audits count |
| Overclaiming enterprise value | — | credibility | no claim that better synthetic data improves production RAG accuracy without a separate controlled experiment |

## 8. Approval gates and decisions

Every paid call, AWS resource, training run, commit and push needs explicit approval. The
decisions currently awaiting the author are listed in [DECISION_LOG.md](DECISION_LOG.md) (status
"proposed"). The ones that block `Paper 3 / P1`:

- G0 acceptance (revised question and design);
- integration option B, which changes the `bedrock-runtime` repository;
- the budget caps;
- moving the bandit code into the platform.
