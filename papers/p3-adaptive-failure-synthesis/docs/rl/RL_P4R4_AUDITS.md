# Paper 3 / RL-P4R4: audits requested in the case review (CPU only, $0)

Four checks the author asked for while annotating the 19 representative cases (`reports/rl_p4r4/case_review.csv`).
They use cached data only: no model calls, no training, no change to R0, the matcher, the validity judges or any
historical result. C is primary; V is exploratory (already inspected); training rollouts and held-out generations
are descriptive.

Script: `scripts/rl_p4r4_audits.py` → `reports/rl_p4r4/audits.json`.

## 1. Rules (fixed before any count was run, 2026-12-13)

### A1 · Does the "conflicting" passage still contain the gold answer? (from Case 2)

Unit: a valid conflict-evidence candidate. Sets: C, V; training rollouts (3 seeds); held-out generations (original
model and the three GRPO seeds).

- `norm(s)`: NFKC, lower case, curly quotes straightened, every non-alphanumeric run replaced by one space.
- **A1a gold kept exactly:** the normalised gold occurs in the normalised source passage at least once, and occurs
  in the normalised candidate passage at least as many times.
- **A1b gold kept with insertions:** not A1a, but the gold's token sequence occurs in the candidate as an in-order
  subsequence inside a window of at most `len(gold tokens) + 15` tokens (Case 2: a clause inserted inside the gold
  phrase).
- **A1 gold kept** = A1a or A1b.
- **A1c addition only:** the token diff from source to candidate (`rl_p4r4_diversity.edit_profile`) removes no
  token and adds at least one.
- Reported: shares per set; overlap of A1 and A1c; on C and V, the panel's contains and strict-misled means for
  flagged vs. unflagged candidates (descriptive); up to 5 examples per set.
- A1 is an **upper bound** on the Case 2 pattern: the gold can legitimately appear twice in a source, or the edit
  can contradict it elsewhere. It flags candidates for review; it does not label them invalid.

### A2 · Identical passages, different judge scores (from Case 4)

Unit: a GRPO group (training rollouts: 8 completions per prompt and step; C / V: `group_id`). Only valid candidates.

- **Duplicate pair:** two valid candidates in the same group whose passages are byte-identical after stripping
  outer whitespace (conflict: and whose alternates are identical after stripping).
- Per pair: does `type_correctness` differ (any; by more than 0.5)? Does the reward differ by 0.05 or more? Does
  any other component differ (`effect`, `preservation`, `diversity`, `quality`)?
- Source of the difference (rollouts only, which log each judge's verdict): which judges' confidences differ; whether
  the two completion strings are byte-identical.
- Per judge, over all valid rollouts: share of "pass" verdicts with confidence ≤ 0.1.
- **Ranking impact** (rollouts; the actual GRPO groups, all 8 completions): set each duplicate cluster's
  `type_correctness` to the cluster mean and change the reward by `0.8 × 0.25 × Δ` (R0's linear weight). Report the
  share of groups whose best candidate changes, and the share of completions whose advantage sign (reward minus the
  group mean) flips.

### A3 · `preservation` and `diversity` (from Cases 16–19)

From the code (`src/ragfailbench/rl/rewards.py`, `training/reward_bridge.py`), then quantified on valid rollouts.

- Recompute `preservation_score` from source and candidate; report the match rate with the logged value.
- Report the character-5-gram Jaccard similarity distribution; the share of candidates penalised for being **too
  similar** (above the band) vs. too different; Spearman correlation between edit size (tokens removed + added)
  and `preservation`, per operator; among minimal edits (conflict: one contiguous replacement of at most the
  alternate's length + 2 tokens; partial: pure deletion of at most 3 tokens), the share penalised and the Spearman
  correlation of passage length with `preservation`.
- Replay the training-time diversity computation per seed (group peers minus identical texts, plus the per-question
  archive of the last 8 valid outputs from earlier steps); report the match rate with the logged value. Report the
  share of valid candidates with an identical valid twin in the group, their mean `diversity`, the share scoring
  1.0, and the reward change if identical twins counted as peers (`0.8 × 0.15 × Δ`).

### A4 · Logged training effect vs. the re-read (from Case 12)

Unit: a C / V item. Compare the logged `components.effect` with the re-read of R0's evaluator on the cached RL-P4R
replies (conflict: `orig_single_order`, R0's hash-fixed order; partial: `orig_r0`).

- Check that the re-read uses R0's settings: model, temperature 0, max tokens 64, system message, prompt string,
  order.
- Report agreement per operator and set, the direction of disagreements, and Case 12's c1.
- Within rollouts, for duplicate pairs (A2), the share whose logged `effect` differs: the same prompt read twice
  during training.

## 2. Results (2026-12-13; descriptive)

One correction after the first run, a counting bug, not a rule change: conflict verification logs four verdicts,
two per judge, so the per-judge tally in A2 keys each verdict by its position (`v0`–`v3`).

### A1 · Gold kept / addition only: rare by this mechanism

| Set | Valid conflict candidates | Gold kept (A1) | of which exact (A1a) | Addition only (A1c) |
|---|---|---|---|---|
| **C** | 507 | **1.6%** (8) | 0 | 0.2% (1) |
| V (exploratory) | 472 | 0.0% | 0 | 0.0% |
| Training rollouts | 3,413 | 1.1% | 0 | 0.1% |
| Held-out, original model | 680 | 1.5% | 0 | 0 |
| Held-out, GRPO seeds 11 / 22 / 33 | 1,110 / 1,021 / 1,026 | 1.5% / 1.7% / 1.8% | 0 | 0 |

The 8 flagged C candidates, read by hand:
- **2 are the Case 2 pattern:** the gold claim stays and a new claim is inserted into it.
  - `s22_g786_c2` is Case 2 itself.
  - `s11_g709_c0` inserts "on the locations of their respective military bases" and also contains Chinese text
    ("亚太地区"), which passed the quality judge.
- **6 are a residual-hint pattern:** the gold mention is replaced, but a nearby phrase still points to it.
  - 5 candidates from one group (`s11_g497`) replace "Luang Supachalasai" but keep "(Bung Supachalasai)".
  - `s33_g236_c1` changes "24 August 1939" to "24 June 1939" but keeps "(backdated 23 August 1939)".
  - These are internally inconsistent passages, like Case 11.

Panel means on C (descriptive; n = 8): contains 0.52 and strict misled 0.52 for flagged candidates, against 0.40
and 0.17 for the others.

Reading:
- The Case 2 mechanism, where the gold is kept and something is added, is rare: about 0.4% of valid C conflict
  candidates.
- GRPO did not make it more common. The held-out rate is 1.5% for the original model and 1.5–1.8% for the seeds.
- A1 does not measure the other "not a real conflict" patterns the review found: non-exclusive claims (Case 12),
  unchanged context that still supports the gold (Cases 11, 13), and a changed concept (Case 8). Their frequency is
  still unknown and needs a separate rule or human labels.

### A2 · Identical passages, different scores: common, and caused by one judge

| | Training rollouts, conflict | Training rollouts, partial | C conflict | C partial |
|---|---|---|---|---|
| Groups / with duplicates | 788 / 328 | 797 / 318 | 80 | 80 |
| Duplicate pairs | 1,743 | 3,790 | 318 | 697 |
| `type_correctness` differs | **40.0%** | 11.7% | 46.9% | 11.5% |
| … by more than 0.5 | 23.1% | 10.3% | 24.2% | 10.5% |
| Reward differs by ≥ 0.05 | 23.8% | 10.8% | 24.2% | 11.1% |
| `effect` differs | 1.0% | 0.5% | 0.0% | 0.6% |
| `preservation`, `diversity`, `quality` differ | 0% | 0% | 0% | 0% |

V is similar: conflict 45.4% / partial 17.5% of pairs differ.

Source:
- In the training logs, the differing confidence is **DeepSeek's first verdict**: 690 of 697 differing conflict
  pairs and 443 of 443 differing partial pairs.
- 82% (conflict) and 92% (partial) of the differing pairs have **byte-identical completions**, so the judge gives
  different confidences to the same input.
- DeepSeek's confidence is almost binary. Its first conflict verdict is ≤ 0.1 in 50%, ≥ 0.9 in 38% and in between
  in 12% of valid rollouts. Over all valid rollouts, 53% of its passes have confidence ≤ 0.1; for gpt-oss it is
  0.02%.
- RL-P4R had already noted that the confidence field means different things for the two judges (M4: certainty of
  the verdict vs. probability that the answer is present). `type_correctness` is the minimum over the judges, so
  R0 inherits this noise.

Impact on GRPO, in groups with duplicates, if each duplicate cluster gets its mean `type_correctness`:
- the group's best candidate changes in **33.5%** of conflict groups and 19.8% of partial groups;
- **6.4%** of conflict and 4.4% of partial completions flip the sign of their advantage.

### A3 · `preservation` and `diversity`: both behave as coded; the code, not data, explains Cases 16–19

**`preservation`** (recomputed values match the logged ones for 100% of valid rollouts):
- It is 1.0 only when the character-5-gram Jaccard similarity to the source lies in a band: conflict 0.65–0.97,
  partial 0.5–0.9. Above the band, a passage is penalised for being **too similar**.
- Penalised as too similar: 35.5% of valid conflict and 52.6% of valid partial candidates. Penalised as too
  different: 0% and 0.4%.
- **Minimal edits are penalised:** 54.9% of minimal conflict edits (vs. 13.3% of other edits) and 99.6% of minimal
  partial deletions (vs. 47.0%).
- Bigger edits score higher: Spearman correlation of edit size with `preservation` is 0.59 (conflict) and 0.71
  (partial).
- **Longer passages are penalised more** for the same minimal edit: Spearman correlation of passage length with
  `preservation` is −0.65 (conflict) and −0.75 (partial), because one changed word moves the similarity less in a
  long passage.
- So in Cases 16, 17 and 19, the larger deletion scoring higher is the band working as written. The band's upper
  limit works against the operator prompt's "change only what is needed".

**`diversity`** (the replay matches the logged value for 96.5% of valid rollouts; the rest is unexplained, possibly
batching):
- The peers are the other valid passages for the same question in the batch, **minus any text identical to the
  candidate**, plus the question's archive of the last 8 valid passages from earlier steps.
- So identical twins in the same batch never lower each other's diversity, while identical copies in the archive
  do. When the archive is empty, the first time a question is seen, a group of identical passages has no peers, and
  `diversity_score` returns **1.0**. That is Case 18.
- **The archive limits the damage:**
  - Diversity is exactly 1.0 for 1.8% of valid conflict and 15.8% of valid partial candidates, and 77% / 69% of those
    have an empty archive.
  - Mean diversity of candidates with an identical twin is 0.063 vs. 0.060 without one (conflict), and 0.294 vs.
    0.117 (partial).
  - If twins counted as peers, the mean reward change for twins would be −0.008 (conflict) and −0.035 (partial).

### A4 · Logged training effect vs. the re-read: the same call, different answers about 0.5–1% of the time

- **Same settings:** the re-read used R0's settings exactly: gemma-3-4b, temperature 0, 64 tokens, the same
  system message and order rule. The rebuilt training prompt equals the re-read prompt for 100% of C and V items.
- **Agreement** with the logged effect:
  - C: conflict 99.4% (3 of 507 differ, all logged 0 / re-read 1), partial 99.1% (4 of 461, all logged 1 / re-read 0).
  - V: conflict 99.6% (2 of 472), partial 99.6% (2 of 451).
- **Case 12's c1** (`s22_g605_c1`) is one of the three C conflict disagreements: logged 0.0, re-read 1.0. The case
  document shows the re-read, not the logged training value.
- **Within training**, duplicate pairs (the same prompt read twice in one batch) differ in `effect` for 1.0%
  (conflict) and 0.5% (partial).
- So the training evaluator is not deterministic at temperature 0 on Bedrock, though the effect is small. The training
  reply text was not logged, so the cause cannot be confirmed further.

## 3. What this changes

- **The largest reward-noise source found is the judge's `type_correctness`, not the evaluator.** It changes the best
  candidate in a third of conflict groups that contain duplicates. That is far more than the evaluator's
  nondeterminism (about 1%).
- **`preservation` works against minimal edits and against long passages.** This is a design choice in the band,
  not a coding error. It should be reviewed before any reward is changed.
- **`diversity` treats identical twins inconsistently.** In-batch twins are excluded from peers, while archived
  copies are counted. The practical effect is small except for partial evidence on first exposure.
- **The Case 2 mechanism is rare (≈ 0.4% of C).** The broader question, whether valid conflicts are real conflicts,
  is not answered by A1 and remains open.

No R0, matcher, judge or historical result was changed. These are findings for the author's review, not adopted
fixes.
