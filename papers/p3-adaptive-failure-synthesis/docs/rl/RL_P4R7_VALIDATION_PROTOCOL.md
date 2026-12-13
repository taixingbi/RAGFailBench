# Paper 3 / RL-P4R7: fresh validation of matcher v4 and candidate R1 (pre-registered)

**Status:** pre-registered 2026-12-13, before any confirmation-set data is read (D097). Nothing in this protocol has
been run.
- **Bedrock (stage S2):** needs the author's approval, a P3.1 quiet-window check, and notice to P3.1 before the
  first call and after the last.
- **GRPO training:** this protocol does not authorise it.

**Frozen inputs:** matcher v4 (`scripts/rl_p4r7_match.py`), the R1 reference implementation
(`scripts/rl_p4r7_r1.py`), and their paper-level dependencies. The sha256 hashes are in
`reports/rl_p4r7/freeze.json` and are checked by `tests/test_rl_p4r7.py`. Any change to these files after this
commit invalidates the evaluation for the changed version. The platform functions R1 uses (`final_reward`,
`char_ngrams`, `jaccard`) are recorded by commit. Any change to them before the evaluation is recorded as a
deviation.

## 1. Data and isolation

- **Confirmation set** (definition: `RL_P4R3_PROTOCOL.md` §5). RL-P4a training-rollout prompts on pages used in
  neither C nor V, with ≥ 2 training-valid candidates:
  - conflict: 106 prompts / 94 pages / 618 valid candidates;
  - partial: 44 prompts / 42 pages / 240 valid candidates.
  - No reply on it has been read.
- **Not used:** C, V and the 80 RL-P4R6 replies. These are development data for v4. The RL-P4R6 labels were
  AI-drafted and author-accepted, not independent human annotation (D095).
- **Not used:** the sealed test sets and the controlled-diversity replication prompts.
- **Single use:** the confirmation set is read once and analysed once, under this protocol. No matcher, reward or
  threshold is changed after its replies are seen. A change requires new data.

## 2. Stages

| Stage | What | Compute | Gate |
|---|---|---|---|
| S1 | Build the confirmation manifest (groups, valid candidates, pages) from the training rollouts and commit it, without reading any reply | CPU | none |
| S2 | Read every valid candidate with R0's training reader (gemma-3-4b) and the panel (Kimi K2.5, MiniMax M2.5, Mistral Large 3). R0's prompt and settings; conflict in both passage orders | Bedrock, est. ≈ $1.50 / ≈ 2.6M tokens (RL-P4R3 §5); cap **$3** | author's approval + P3.1 window |
| S3 | Draw the matcher-labelling sample (§3) and produce a blind sheet | CPU | none |
| S4 | **Human** labels on the sheet by the author | — | — |
| S5 | Matcher evaluation (§4), then reward evaluation (§5) | CPU | S4 complete |

## 3. Matcher-labelling sample (S3)

- **Frame:** confirmation replies of the 4 readers above. Technical replies (empty, an error, cut off) under any
  matcher are excluded. Unit = one reply.
- **Random stratum, per operator: 60 replies.**
  - Answer-type stratified (the RL-P4R6 heuristic), proportional, at least 3 per type.
  - Conflict: at most 1 reply per group, passage order 30 / 30.
  - Partial: at most 2 per group (only 44 groups).
- **Enriched strata, per operator, reported separately:**
  - up to 15 replies where v4 ≠ v2 on the strict indicator or the coarse label;
  - up to 15 where v4 ≠ v3.
  - Both exclude groups in the random stratum where possible.
- **Seed** 20261214. **Blinding** as in RL-P4R6: reader, matcher labels, stratum and answer type go into a sealed
  key; the rows are shuffled.
- **Labels:** written by the author, blind, with `MATCHER_V3_ANNOTATION_GUIDE.md` (same taxonomy).
  - **No AI-drafted labels** in the primary analysis. If labels are AI-drafted or AI-assisted, this is recorded,
    and §4's M-criteria count as **not met** (validation requires independent human labels).
  - An AI review may be collected afterwards as a second annotator. Its agreement with the human labels is
    reported, and it does not replace them.

## 4. Matcher criteria (per operator; random stratum; strict indicator)

| ID | Criterion |
|---|---|
| M1 | v4 accuracy ≥ 0.90, and its Wilson 95% lower bound ≥ 0.80 |
| M2 | v4 is non-inferior to v2 **and** to v3: the paired accuracy difference has a 95% group-bootstrap lower bound > −0.05 (2,000 reps, seed 2026) |

- **v4 is validated for an operator** if M1 and M2 both hold. This decides only whether R1-E4 may use v4 on that
  operator. It does not adopt v4 elsewhere.
- **Also reported, with no threshold:**
  - macro-F1 and per-category precision and recall (full taxonomy);
  - confusion matrices;
  - acknowledgement and abstention agreement;
  - exact McNemar tests;
  - the enriched strata, read as "who is right when they disagree".

## 5. Reward evaluation (S5; after §4)

**Arms:** R0 (logged), R1-E0, and R1-E4 (only on operators where v4 is validated). Each arm is computed for every
valid candidate of every confirmation group.

**Targets** (panel mean of the strict indicator, over both orders for conflict):
- **T-main:** classified with v4 if validated for the operator, otherwise with v2.
- **T-alt** (circularity check): classified with a different matcher. That is v2 if T-main uses v4, and the
  registered matcher if T-main uses v2.

**Metrics:**

| Family | Metric | Comparison |
|---|---|---|
| **R: ranking** | pooled within-group pairwise concordance of reward with target | arm − R0, page-cluster bootstrap 95% CI (2,000 reps, seed 2026) |
| **B: best-of-N** | target of the top-reward valid candidate minus the group's mean target (N = group's valid candidates; ties averaged) | arm − R0, same bootstrap |
| **G: guards** | validity gate (top candidate valid) = 100%; share of top choices flagged (secondary number change, gold kept) not above R0's; reward difference between identical candidates | descriptive |

**Pre-registered readings, per operator:**
- **Ranking improvement:** the R CI under T-main lies above 0, **and** the R point estimate under T-alt is ≥ 0.
- **Selection improvement:** the B CI under T-main lies above 0.
- **Harm:** an R or B CI under T-main lies below 0, or a guard fails.
- **R1 can be proposed for a GRPO pilot** only if both of these hold:
  - a selection improvement on at least one operator;
  - no harm on any operator.

  Otherwise R1 can still be proposed on its engineering merits (fixing artefacts), but explicitly **without** a
  claim of better selection. The decision is the author's.

**Power:** partial has 44 groups, so partial CIs will be wide. Conflict is the primary operator for R and B.

## 6. Three separate kinds of improvement

| Kind | Question | Evidence | Does not imply |
|---|---|---|---|
| **Matcher accuracy** | Does the matcher label replies as a human would? | §4, human labels | that a reward built on it ranks or selects better |
| **Reward ranking** | Does the reward order a group's candidates as the panel does? | §5 R, against a target that does not share the arm's matcher (T-alt) | that the top choice is better (ranking gains can sit among middle candidates) |
| **Best-of-N** | Is the reward's top choice better than an average candidate, more than under R0? | §5 B | a training gain: GRPO uses group-relative advantages over the whole group, not only the top choice, and offline groups are not on-policy |

These three are reported in separate tables and never merged into one score. A training claim needs a separate,
approved GRPO experiment.

## 7. Fixed in advance

- Seeds: 20261214 for sampling, 2026 for the bootstrap. Thresholds, strata, arms and targets are as above.
- Deviations are recorded as deviations and are not fixed silently.
- If S2 truncates more than 2% of replies for a reader, those replies are reported. The analysis treats them as
  technical (excluded) and runs no re-read.
