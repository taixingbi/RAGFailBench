# Paper 3 / RL-P4R8: Controlled Generation Experiment (plan; **not run**)

**Status:** proposal for the author's decision. Nothing has been generated, read or trained.

**Approvals needed, each separately:**
- the GPU instance;
- the Bedrock calls and the budget;
- the human annotation.

**Bedrock window:** must be agreed with P3.1. Its no-call window runs Mon Dec 14, 08:30 ET to Wed Dec 16, 08:00 ET.
Paper 3 makes no Bedrock calls until P3.1 reports complete (about Thu Dec 17).

**Numbers:** `scripts/rl_p4r8_plan.py` → `reports/rl_p4r8/experiment_plan.json`.

This plan **revises** `CONTROLLED_DIVERSITY_EXPERIMENT_PLAN.md` (RL-P4R4, conflict-only, not run) using the RL-P4R8
evidence:

| Change | Why (RL-P4R8 evidence) |
|---|---|
| **Primary operator: partial evidence.** Conflict becomes an optional module. | Conflict strategy explains no more within-group behaviour than chance (η² 0.02 vs null 0.03), held-out selection headroom is +0.02, and readers cannot reproduce conflict effects across passage orders (0.49–0.59). Partial strategy explains well above chance (η² 0.49 vs null 0.18), and its rewards already capture the held-out headroom. |
| **Primary endpoint: held-out selection gain (XR2)** replaces TSG. | XR2 (2 panel readers select, the 3rd scores) is the held-out multi-reader bound. TSG used a single selecting reader, which RL-P4R8 shows is noisier (XR < XR2). |
| **Arms target removal strategies** instead of conflict alternates. | The partial strategies differ in behaviour: clause removal → abstention; less-specific replacement / component removal → under-specification. |
| **A fresh, never-inspected confirmation stage.** | 72 partial prompts on 60 pages are unused by C, V, CF, dev and RL-P3b. |
| **Matcher-independent target added.** | `MATCHER_INDEPENDENT_EVALUATION_PLAN.md` |

## 1. Question

Does deliberately varying **how** partial evidence is removed produce candidate groups whose behavioural differences
are **reproducible across readers** (a larger held-out selection gain)? Does it also produce more valid, effective
failures (incorrect specific answers rather than appropriate abstention)?

## 2. Arms (partial evidence)

- Every arm uses **Qwen2.5-7B-Instruct with no adapter**, which isolates generation from RL-P4a training.
- Every arm uses the B00 partial prompt with the stated change, and 8 final candidates per question.

| Arm | Manipulation | Change to the B00 partial prompt | Manipulation check vs A0 |
|---|---|---|---|
| **A0 original** | none | unchanged | — |
| **A1 lexical** | surface wording | "Remove the answer, and rewrite the sentence that contained it in your own words." | bigram distance higher; strategy mix unchanged (±0.1 in effective number) |
| **A3 explicit strategy diversity** | how the evidence is removed | 2 candidates each of 4 assigned strategies: minimal span deletion; supporting-clause removal; less-specific replacement; removal of one component (compound golds) or of several supporting facts (others) | strategy effective number ≥ 3.0 (A0 1.48); ≥ 3 strategies per group |
| **A4 targeted removal** | the strategies associated with non-abstention | 4 less-specific replacements at different specificity levels (category, approximate, relative, generic) + 4 removals that keep related same-type facts nearby (distractor retained) | ≥ 6 of 8 candidates classified as replacement / component or distractor-retained; abstention-prone clause removals ≤ 1 per group |

- **A2 (semantic diversity)** of RL-P4R4 is dropped for partial. Its partial analogue (which facts are removed)
  overlaps A3.
- Every arm keeps the operator's validity rules: the answer is not inferable from the passage, and the passage does
  not say that something was removed.
- **Validity** is the RL-P4a training gate (deterministic checks plus the two judges), unchanged.

## 3. Held constant

| Item | Value |
|---|---|
| Questions | identical across arms (paired) |
| Candidates | 8 per question per arm |
| Decoding | temperature 1.0, top-p 1.0, max 384 tokens per candidate, fixed seeds |
| Generation budget | ≤ 8 × 384 completion tokens per question per arm; generated tokens reported |
| Readers | gemma-3-4b (training reader) + panel (Kimi K2.5, MiniMax M2.5, Mistral Large 3); R0's reader prompt; temperature 0; one order (partial) |
| Targets | **v2 primary**, registered secondary, v4 exploratory; explicit abstention (nearly matcher-free); blind human sample |

## 4. Endpoints

**Primary:** ΔXR2 at N = 8 (arm − A0, paired by question).
- XR2 is the strict-rate gain of the held-out selector (2 panel readers select, the 3rd scores, averaged over the 3
  splits) over a random **valid** pick, under the v2 target.

**Secondary:**
1. Valid-and-effective rate and validity rate, separately (all panel-scored).
2. Response-class distribution: abstention, incorrect, under-specified (v4, exploratory), correct-unsupported.
   Reported separately, never merged.
3. Share of groups with a reader-agreed contrast pair; distinct valid passages per group.
4. Reward capture: R0 and R1 strict gain over a random valid pick, and as a fraction of XR2.
5. Training-reader transfer: TR→P gain.
6. **Human target:** the blind four-way class on a 120-reply stratified sample per stage (no AI assistance).

## 5. Data

| Stage | Questions | Pages | Role |
|---|---|---|---|
| **1: development** | the 160 DEV partial questions (C ∪ V) | 149 | arm comparison; development-grade (questions known, candidates new) |
| **2: confirmation** | the **72 unused partial prompts** (training distribution, never in C, V, CF, dev or RL-P3b) | 60 | best stage-1 arm vs A0; never inspected before the run |

- CF (consumed), V-as-validation, dev, RL-P3b and sealed sets are not used.
- Stage 2's manifest is committed before any read, as in RL-P4R7.

## 6. Sample size and power (from DEV)

The per-question SD of the XR2 gain is **0.133** (partial) and 0.122 (conflict). Questions needed for 80% power are
paired with correlation ρ:

| Δ XR2 | ρ = 0 / 0.3 / 0.5, Holm α = 0.0125 two-sided (stage 1, 3 arms) | ρ = 0.3, one-sided 0.05 (stage 2) |
|---|---|---|
| +0.02 | 987 / 691 / 494 | 383 |
| +0.03 | 439 / 307 / 220 | 171 |
| +0.05 | 158 / 111 / 79 | 62 |

- **Stage 1 (160 questions)** can detect a ΔXR2 of about **+0.05**, more than doubling the current achievable gain of
  +0.039. It cannot reliably detect +0.02 or +0.03.
- **Stage 2 (72 questions)** can confirm about +0.05 (one-sided).
- **The level endpoint is far noisier** (SD 0.32). Detecting a +0.05 change in the valid strict rate needs about 460
  questions, so level effects are secondary and descriptive unless they are large (≥ +0.10).
- Detecting smaller effects would need new questions from the corpus: a question-generation step, more cost and a
  new pipeline to validate. That is not proposed.

## 7. Gates (fixed now, before any data)

**Stage 1. An arm "increases the learnable signal" only if all of these hold:**
1. Its manipulation check passes, with the paired difference CI in the intended direction.
2. **ΔXR2 ≥ +0.05**, with a Holm-adjusted (3 arms) page-bootstrap CI lower bound > 0.
3. Validity rate ≥ A0's − 10 points.
4. The share of groups with a reader-agreed contrast pair is not lower than A0's.
5. On the blind human sample, the arm's share of "incorrect specific answer" is not lower than A0's by more than 0.05.
   This guards against an apparent gain coming only from the matcher's under-specified boundary.

**Stage 2:**
- Only the best passing arm is read, together with A0.
- **Replication:** ΔXR2 > 0 with a one-sided 95% CI lower bound > 0.
- The pooled estimate over 232 questions is reported.

**Interpretation, fixed in advance:**
- **Generation strategy helps:** an arm passes both stages. This leads to a separate proposal: a partial-specific
  GRPO pilot with the diversified generator and a held-out-panel or human-validated objective. Passing does **not**
  authorise training.
- **Generation strategy does not help:** A3 or A4 passes its manipulation check, but the ΔXR2 CI upper bound is
  < +0.05. This, together with RL-P4R8, supports **stopping effectiveness-focused RL** and consolidating the paper.
- **Inconclusive:** anything else, reported as such.
- **No gate-chasing:** all arms and endpoints are reported, and no prompt changes after stage-1 data are seen.

## 8. Cost, tokens and compute

| Item | Basis | Expected |
|---|---|---|
| GPU generation: 6,272 candidates (stage 1: 4 arms × 160 × 8; stage 2: 2 × 72 × 8) | g6e.xlarge on demand, $1.861/h; 2.0–3.4 h including setup (scaled from the RL-P4R4 estimate) | **$3.7–6.4** |
| Validity judges | about 80% of candidates reach the judges, at $0.00045 each | $2.3 |
| Reads, stage 1 (about 3,650 valid × 4 readers) | RL-P4R7 ledger: $0.000295 and 509 tokens per request | $4.3 (7.4M tokens) |
| Reads, stage 2 (about 820 valid × 4) | same | $1.0 (1.7M tokens) |
| Human annotation (2 × 120 replies + 100-reply abstention audit) | author time | $0 |
| **Total** | | **≈ $11.3–14.0** |

**Proposed hard caps:** Bedrock **$9** and GPU **$7**, so **$16** overall.
- Bedrock: one phase ledger and a shared BudgetGuard.
- GPU: an instance time limit plus auto-stop.

**Optional conflict module (not recommended now):**
- A0 vs A3 (distinct alternates) from the RL-P4R4 plan on the 160 DEV conflict questions.
- About $4.6 in reads (8.0M tokens), $0.9 for judges and about 1 extra GPU hour.
- It would need its own approval and cap.

**Budget:**
- RL-P4 has $52.29 remaining; less RL-P4e's protected $18, that leaves $34.29.
- This experiment would leave **≥ $18.29** within RL-P4, with RL-P4e untouched.

**Tokens:**
- About 9.1M reader tokens plus judges, above the 5M pilot allowance agreed with P3.1.
- It needs a P3.1 window after P3.1's campaign, and P3.1 is told before the first call and after the last.

**AWS:** the existing role, S3 bucket and security group; no IAM changes. The GPU launch needs its own approval. No
local GPU is used.

## 9. Risks

- **A4 may lower validity**, by leaving an inferable answer through a nearby same-type fact. Gate 3 bounds it, and
  the judges check inferability.
- **Readers may abstain anyway.** Capable readers abstain on about 74% of partial candidates. If every arm stays near
  that ceiling, the experiment will show that partial failures cannot be made much more effective against these
  readers. That is a publishable negative result.
- **Stage 1 reuses DEV questions.** Stage 2 on fresh pages guards against question-level overfitting.
- **The under-specified boundary is matcher-sensitive.** Gate 5 and the v4 / registered columns cover it, and human
  labels decide.
