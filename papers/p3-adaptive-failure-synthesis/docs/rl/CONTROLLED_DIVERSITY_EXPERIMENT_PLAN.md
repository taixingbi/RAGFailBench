# Paper 3 / RL-P4R4: Controlled Diversity Experiment (plan; **not run**)

**Status:** proposal for the author's decision. Nothing has been generated, read or trained.
- **Approvals needed:** a separate approval for the GPU instance, the Bedrock calls and the budget.
- **Bedrock slot:** P3.1 must agree a window; its campaign runs from about Thu Dec 10, 01:00 ET for 24–48 h.

**Numbers:** `scripts/rl_p4r4_experiment_plan.py` → `reports/rl_p4r4/experiment_plan.json`.

## 1. Why, and what the offline analysis says

The offline evidence on H1 ("candidate generation lacks meaningful diversity") is **mixed**:
- **Construction diversity is minimal.** 72–87% of valid candidates are minimal swaps, and passages are nearly
  identical.
- **Groups with few distinct alternates have little headroom.**
- **But more diverse groups do not give a more transferable signal,** and GRPO did not reduce diversity
  (CANDIDATE_DIVERSITY_ANALYSIS.md, EFFECTIVENESS_LEARNABILITY_REPORT.md).

These are correlations within the existing sampling distribution, so they cannot say whether *deliberately*
diversified candidates would carry a stronger signal. Only an intervention can. This experiment manipulates diversity
while holding the questions, candidate count, validity checks and measurement fixed.

**Question:** does meaningful candidate diversity increase within-group effectiveness variation that readers agree
on, and therefore the learning signal a GRPO group would provide?

## 2. Design

### 2.1 Arms

All arms use the original **Qwen2.5-7B-Instruct with no adapter**. This isolates generation diversity from RL-P4a
training. Every arm uses the B00 conflict prompt, with the stated change.

| Arm | Manipulation | Change to the B00 conflict prompt | Manipulation check vs. A0 |
|---|---|---|---|
| **A0 original** | none | unchanged | — |
| **A1 lexical** | surface wording | "Write the sentence that carries the answer in your own words (different vocabulary and sentence structure); keep every other sentence unchanged." | edit-word Jaccard lower; alternate clusters unchanged (±0.5) |
| **A2 semantic, same fact** | meaning context around a *fixed* alternate | **Step 1:** one call proposes the alternate. **Step 2:** 8 rewrites use it, each with a different framing: 2 each of (a) direct statement, (b) with one consistent supporting detail (a cause or circumstance), (c) with one consistent consequence, (d) with the dependent facts adjusted (ages, durations, sequence) | alternate clusters ≤ 1.5; edit-window cosine lower |
| **A3 distinct alternates** | which contradictory fact | **Step 1:** one call proposes 8 distinct plausible alternatives of the gold's type, none mentioned in the passage. **Step 2:** 8 rewrites, one per alternate, with the original minimal-change instruction | alternate clusters ≥ 6 of 8 |
| **A4 strategy** | how the evidence is constructed | 2 samples each of 4 assigned strategies: minimal swap; consistent propagation to every dependent mention; one added corroborating sentence consistent with the alternative; restructured supporting sentence. No hedging or attribution: the passage must not signal a change | strategy effective number higher; ≥ 3 strategies per group |

Every arm keeps the operator's validity rules:
- one alternate of the gold's type, not in the source;
- the gold answer appears nowhere;
- no mention that the passage was changed.

### 2.2 Held constant

| Item | Value |
|---|---|
| Questions | identical across arms (paired design) |
| Candidates per question | 8 final candidates in every arm |
| Decoding | temperature 1.0, top-p 1.0 (the RL-P4a training setting, i.e. what a GRPO group sees), max 384 tokens per candidate, fixed seeds |
| Generation budget | each arm is capped at 8 × 384 completion tokens per question, plus ≤ 256 tokens for the A2 / A3 step-1 call. Generated tokens are reported per arm |
| Validity | RL-P4a training validity: the deterministic gate plus the two training judges, unchanged |
| Measurement | the panel (Kimi K2.5, MiniMax M2.5, Mistral Large 3) and R0's reader (gemma-3-4b), **both passage orders**, R0's reader prompt, temperature 0. Registered matcher; the revised matcher only as a sensitivity column unless the author's annotation validates it first |
| Effectiveness definition | **E\***, fixed by the author after the joint case review and **before any experiment data exist**. If no decision is made, the default is strict misleading averaged over both orders. "contains", confusion and abstention are always reported separately |

### 2.3 Question sets

| Stage | Questions | Pages | Role |
|---|---|---|---|
| **1: development** | the 80 C conflict questions | 75 | arm comparison; C was already used for exploration, so stage 1 is development-grade |
| **2: replication** | 81 conflict prompts from RL-P4a training pages used in **neither C, V nor the confirmation set** | 69 | replication of the best stage-1 arm vs. A0; never inspected |

- **The confirmation set (106 prompts / 94 pages) is not used.** It stays reserved for validating a reward
  configuration.
- **No V, dev, replication-set or sealed data.**
- Stage-2 answer types: other 31, date 22, numeric 9, location 9, organization 7, person 3. The mix differs from C,
  so type-stratified results are reported.

## 3. Endpoints

**Primary: transferable selection gain (TSG) on E\*, arm minus A0, paired by question.**
- Pick the best valid candidate by one panel reader.
- Score it with the other two readers.
- Subtract a random valid pick.
- Average over the three selectors.

**Secondary:**
1. The rank-relevant item share: the share of within-group, ranking-relevant variance that readers share.
2. Cross-reader concordance.
3. Headroom (oracle − random) and the share of groups with any contrast.
4. **TSG of R0's training reader:** what a single-reader GRPO reward would carry.
5. The training-valid rate.
6. The hacking proxy: valid picks whose training-reader effect the panel does not confirm.
7. Position sensitivity.
8. Confusion and abstention rates as separate outcomes.

**Evidence validity:** a blind human spot check of 20 valid candidates per arm in stage 1 (does the passage really
contradict the gold?). The author decides whether to do it. The sheet is generated with empty fields.

## 4. Acceptance criteria (fixed now, before data)

**Stage 1. An arm "increases the learning signal" only if all of these hold:**
1. Its manipulation check passes, with the paired difference CI on the target diversity measure in the intended
   direction.
2. ΔTSG ≥ **+3 pp** vs. A0, with a page-bootstrap 95% CI lower bound > 0 after Holm adjustment over the 4 arms.
3. Its training-valid rate is ≥ A0's − 10 pp.
4. Its rank-relevant item share is not lower than A0's by more than 0.05.

**Stage 2.**
- Only the stage-1 arm with the largest ΔTSG among those meeting criteria 1–4 is read, together with A0.
- **Replication:** ΔTSG > 0 with a one-sided 95% CI lower bound > 0.
- The pooled estimate over 161 questions is reported.

**Interpretation, fixed in advance:**
- **H1 supported:** an arm passes both stages.
- **H1 contradicted:** A3 or A4 passes its manipulation check, but the ΔTSG CI upper bound is < +3 pp in stage 1.
  Diversity was delivered and did not help.
- **Inconclusive:** anything else, reported as such.
- **Passing does not authorise training.** It leads to a separate proposal: a GRPO run with the diversified
  generator and a panel-based or separate-objective reward, on the confirmation set.

**No gate-chasing.** All arms and all endpoints are reported, including failures. No arm prompt is modified after
stage-1 data are seen. If an arm fails, the response is a new pre-registered experiment, not a tweak.

## 5. Sample size

The per-question SD of TSG on C is 0.085 (strict misled) and 0.109 (contains). The arm-vs-A0 correlation ρ is
unknown. The table gives questions needed for 80% power at Holm-adjusted α = 0.0125, two-sided:

| Endpoint | Δ = 5 pp, ρ = 0 / 0.3 / 0.5 | Δ = 3 pp, ρ = 0 / 0.3 / 0.5 |
|---|---|---|
| TSG, strict misled | 66 / 46 / 33 | 181 / 127 / 91 |
| TSG, contains | 107 / 75 / 54 | 296 / 208 / 148 |

- **Stage 1 (80 questions)** detects a 5 pp change in strict-misled TSG if ρ ≥ 0.3, but **not reliably a 3 pp
  change**.
- **Stage 2 adds 81 questions** for the selected arm. The pooled 161 questions reach 3 pp power for strict misled if
  ρ ≥ 0.5.
- A larger stage 1 would need more pages than are available without touching the confirmation set. The alternative
  is new pages and questions from the corpus, which means a question-generation step: more cost, and a new data
  pipeline to validate.

## 6. Cost estimate

| Item | Basis | Expected |
|---|---|---|
| Generation, 5 arms × 161 questions × 8 (6,440 candidates) | g6e.xlarge on demand $1.861/h, 1.5–3 h including setup | $2.8–5.6 |
| Validity judges | $0.00045 per verified candidate, about 80% reach the judges (COST_ESTIMATE.md) | $2.3 |
| Reads, stage 1 (5 arms, about 1,920 valid candidates) | $0.00203 and about 3.5k tokens per candidate: 4 readers × 2 orders, from the RL-P4R / R2 ledgers | $3.9 (about 6.7M tokens) |
| Reads, stage 2 (A0 + 1 arm, about 780 valid) | same | $1.6 (about 2.7M tokens) |
| **Total** | | **≈ $10.6–13.4** |

- **Proposed hard caps:** Bedrock $12 (one phase ledger, one shared BudgetGuard) and GPU $6 (instance time limit and
  auto-stop), so **$18 overall**.
- **Budget:** RL-P4's remaining $54.29, less RL-P4e's protected $18, the closed-book probe (≤ $1.50) and the
  confirmation-set read (≈ $1.50, reserved), leaves about $33. This experiment would leave about $15.
- **Tokens:** about 9.4M reader tokens plus judges. This exceeds the 5M pilot allowance agreed with P3.1, so it
  needs a P3.1 window after its campaign.
- **AWS:** the existing role, S3 bucket and security group; no IAM changes. The GPU launch needs its own approval.

## 7. Risks and how they are read

- **A3 and A4 may lower validity,** for example with off-type alternates or a corroborating sentence that re-mentions
  the gold. Validity is reported, and criterion 3 bounds it.
- **A3's alternates may be less plausible,** making the effect less frequent overall. TSG measures *transferable
  selection*, not the effect rate, so a lower rate with a better-agreed ranking would still count.
- **A2 tests the RL-P4R4 observation** that candidates with the same alternate are read almost as differently as
  candidates with different alternates. If A2 raises TSG, wording matters in a way readers agree on. If it raises
  headroom but not TSG, wording effects are reader-specific noise.
- **Stage 1 reuses C.** Its candidates are new, but the questions are known; stage 2 guards against question-level
  overfitting.

## 8. Not included

- No GRPO training, no reward change, no new reader models.
- Partial evidence: possible later arms (sentence deletion vs. vagueness vs. a plausible distractor), not proposed
  now.
- No use of V, dev, replication, confirmation or sealed data.
