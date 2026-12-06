# Paper 3 / P0 — Gap and novelty analysis

Sources are in [LITERATURE_REVIEW.md](LITERATURE_REVIEW.md); repository facts in
[COMPONENT_INVENTORY.md](COMPONENT_INVENTORY.md); numbers in `reports/p0/` (from
`scripts/p0_audit.py`, offline).

## 1. Candidate contributions vs. what exists

| # | Candidate contribution | Prior work | Status |
|---|---|---|---|
| 1 | Adaptive multi-model framework for failure-aware RAG data synthesis | single-generator RAG data generators (DataMorgana, RAGEval, Know Your RAG, UAEval4RAG); adaptive benchmark construction with one LLM (AutoBencher); bandit routing for answering queries (MixLLM, BaRP, LLM Bandit) | **combination not found**; each part exists. A framing / systems contribution at most; not a method contribution |
| 2 | Validity-constrained, cost-aware synthesis policy | cost-aware bandit routers (MixLLM latency / cost penalty, ParetoBandit budgets); validity gates in UAEval4RAG and Paper 1; red-teaming shows failure-only rewards collapse | the **gate + cost-per-valid-sample objective for evaluation data** was not found; the mechanisms are standard |
| 3 | Systematic study of model complementarity across RAG failure types | multi-model diversity known in general (survey arXiv 2412.02980); teacher choice not predicted by scale (Polyglot Teachers) | **open for RAG failure data**. This is the most defensible empirical contribution, and it stands even if bandits do not help |
| 4 | Static vs. learning-based synthesis policies under matched budgets | routing literature compares routers with static baselines for **answer** quality | open for **data synthesis**; the outcome is uncertain (see §3) |
| 5 | Downstream utility and cross-domain generalization of adaptively synthesized data | AutoBencher measures difficulty and novelty; RAG generators report diversity; few report **regression-detection power** | partly open; needs careful utility metrics (EXPERIMENT_PROTOCOL §6) |
| 6 | Transition from policy optimization to generator training | Montessori-Instruct (DPO-trained teacher), CRT (RL generator with novelty), Know Your RAG (fine-tuned cheap generator) | trained generators exist; a comparison against frozen-model routing **at equal cost** is a possible follow-up, optional |

**Novelty assessment:** applying contextual bandits to data synthesis is **not novel as a
method**. A defensible paper rests on three things, and its strength depends on the results:
- the problem setting: validated RAG failure data, a cost per valid sample objective, and a
  cold-start new corpus;
- the complementarity study (contribution 3);
- a rigorous matched-budget comparison against strong static baselines (contribution 4).

No novelty is claimed before P2 and P3 evidence exists.

## 2. Facts from the repository that change the design

1. **Most failure injection in Paper 1 is deterministic.**
   - LLMs generate the clean QA seeds and the conflict alternates. The other five operators are
     rule-based, and four of them pass automatic verification at 92–100% (chunk boundary 81%).
   - If only the generator of the clean QA is routed, adaptive routing changes **seed quality**,
     not the failure injection itself.
   - For model choice to matter for failure data, Paper 3 needs **LLM-based failure operators**.
2. **Operators listed in the Paper 3 brief that do not exist yet:** outdated information,
   partial evidence and multi-hop failures. Paper 1 implements missing evidence, hard negative,
   conflict, context noise, chunk boundary and evidence position. The new ones would be
   LLM-based rewrites of passages, which is where generator choice plausibly matters most.
   Candidates:
   - outdated information: rewrite a time-sensitive fact; QA records already carry
     `is_time_sensitive`;
   - partial evidence: a passage that keeps one of two required facts;
   - multi-hop: questions spanning two chunks.
3. **Generation is cheap, and evaluation dominates cost.** Recomputed at 2026-12-06 prices, the
   final invocation of one Paper 1 seed run cost about **$12.1**:
   - QA generation $0.32 for 1,000 candidates;
   - validation $0.14;
   - alternates and absence judge $0.02;
   - **evaluation and correctness judge $11.69**.

   Cost-per-valid-sample gains in generation are therefore small in absolute dollars, unless
   generators are expensive, verification uses several judges, or the corpus is large. The cost
   objective must include **verification**, which with two judges can exceed generation, and
   should be reported per validated **failure case**, not only per clean seed.
4. **Acceptance varies strongly with context for one generator** (`qwen3-32b`; 3 seed runs;
   `reports/p0/validation_by_stratum.csv`):
   - by answer type: person 42%, organization 42%, location 81%, numeric 84%, date 91%;
   - by difficulty: easy 81%, medium 74%, hard 63%.

   Context therefore predicts validity. Whether **different generators rank differently across
   these strata** (complementarity, H1) is unknown. Paper 1 has one generator; the only
   multi-model evidence is a 9-chunk trial in `docs/models.md`.
5. **Automatic verification is lenient on the one LLM-based operator.**
   - Conflict cases pass automatic verification at 100%, but the human audit judged 7 of 9
     valid (`reviews/audit_v2`); all other operators were 9 of 9.
   - Clean-seed human acceptance was 84% and 86% (two annotators, n = 50), against 74.8%
     automatic acceptance of candidates.
   - The verification layer must be calibrated against humans before it serves as a reward
     (Gate 1).
6. **Paper 1 logs cannot evaluate routing policies offline.** They come from one generator with no
   randomisation or propensities, and they are append-only across several invocations (2
   generation, 3 validation and 7 evaluation sessions per seed run). They give token, latency
   and retry priors only.

## 3. Will adaptive routing beat strong static routing? (risk to H2)

If complementarity exists but is stable per stratum, **static routing selected on dev (B03)
captures it**, and a contextual bandit can at best match it, minus its exploration cost. A
bandit has a real advantage only when:

- **(a) cold start:** a new enterprise corpus with no dev labels, where the budget pays for
  exploration as well as production. This is the production workflow in the brief.
- **(b) non-stationarity:** model updates, price changes, models added or retired.
- **(c) fine context:** context finer than any static table can be estimated for.

The fair comparison for (a) is **explore-then-commit static routing** under the same total
budget: spend a share on uniform screening, then fix the best arm per cell. Added as **B03-ETC**
in [EXPERIMENT_PROTOCOL.md](EXPERIMENT_PROTOCOL.md).

## 4. Recommendation

**Proceed, with a revised research question and design.** Do not proceed as originally phrased.

Revisions:
1. **Primary question:** "Under a fixed budget on a new corpus, does adaptive allocation among
   frozen generators yield more **independently verified** RAG failure cases (and better coverage)
   than the strongest single generator and explore-then-commit static routing?"
   Complementarity (H1) is the gating empirical question (Gate 2).
2. **Add LLM-based failure operators** (at least two of: outdated information, partial
   evidence, LLM-written conflicting passage), so generator choice affects the failure data
   itself. Keep the deterministic operators as fixed post-processing shared by all methods.
3. **Controller reward from verification only** (validity gate, quality, coverage gain,
   cost). Downstream utility on evaluated models is measured only in confirmatory evaluation on
   a held-out panel, to avoid optimising "make the panel fail".
4. **Calibrate verification against blinded human labels** before it is used as a reward
   (Gate 1), and correct estimates with a small audit, e.g. prediction-powered inference as in
   ARES.
5. **Position against AutoBencher and the bandit-routing literature** explicitly. Report a
   negative H2 as a result: "static routing suffices" is useful to practitioners.

Stop or change direction if Gate 2 fails, i.e. no generator × stratum interaction beyond noise on
dev. In that case the paper would become a cost- and validity-oriented model comparison for RAG
failure-data generation, without the bandit.
