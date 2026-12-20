# Paper 3 — Revision plan after the simulated review (D111; for author approval)

**D112 status.**
- WP1 items 1.1–1.3 (within-operator split, normalized advantages, stage split per contrast) are done.
- Also done: 1.9 (195-question clusters), 1.10 (seed t interval), 1.11 (format-failure taxonomy; truncation 1 of
  953) and 1.15 (Figure A3 provenance).
- 1.12 is not possible: replication outputs exist only for the selected checkpoints.
- The other WP1 items remain open.
- See [PAPER3_D112_REANALYSIS_REPORT.md](PAPER3_D112_REANALYSIS_REPORT.md) and
  [PAPER3_D112_MANUSCRIPT_RECOMMENDATIONS.md](PAPER3_D112_MANUSCRIPT_RECOMMENDATIONS.md).
- §1's preliminary "+4.9 / +1.8" numbers are now final, with CIs: +4.94 [2.65, 7.22] and +1.84 [−0.43, 4.08].

**Baseline:** the D110 manuscript (commit `488d25d`) is the master and is preserved. Nothing below has been applied
to the manuscript. The plan follows the review package:
- [PAPER3_SIMULATED_PEER_REVIEW.md](PAPER3_SIMULATED_PEER_REVIEW.md);
- [PAPER3_REVIEWER_OBJECTIONS.md](PAPER3_REVIEWER_OBJECTIONS.md), whose IDs O*, M* and P* are used below;
- [PAPER3_CLAIM_STRESS_TEST.md](PAPER3_CLAIM_STRESS_TEST.md).

**Principles:**
- No pre-registered outcome is reinterpreted.
- New analyses are post hoc and labeled so.
- Every new number enters the claim registry before it enters the text.
- The master manuscript is not shortened or converted to a template before a venue is chosen.

## 1. Overall assessment

The registered result and the pre-registered negative and inconclusive outcomes stand. Two post hoc interpretations
do not survive as written.

1. **Decomposition 1 (O1).** The "−1.3 pp effectiveness part" and the "validity share 1.19" come from pooling across
   operators. Within operators, every effectiveness-given-validity difference is positive, and the stratified split
   is about +4.9 (validity) and +1.8 (effectiveness, inconclusive). The qualitative conclusion "the gain is mostly
   automated validity; no effectiveness improvement detected" survives. The numbers and the "accounted for"
   phrasing do not.
2. **Learnability (O2).** "Advantages carry almost no information about behavioral effect" is not established,
   because GRPO standardizes rewards within each group and all-valid groups learn only from within-valid variation.

A third issue is a factual error in the text (O4: held-out models were used for checkpoint selection on dev). It
has to be corrected but does not change the result.

The paper's framing ("what RL learns: mostly checkable constraints; effectiveness gains not detected under these
labels; semantic validity untested") remains supportable. It needs more modest numbers and sharper caveats.

## 2. Work packages

### WP1. Existing-artifact analyses (CPU, offline, $0; needs author approval to start)

| # | Analysis | Resolves | Output |
|---|---|---|---|
| 1.1 | Operator-stratified Shapley split (equal operator weights), with CIs on the registered draws, both contrasts; keep the pooled split as a secondary estimand | O1, S2 | `decomposition.json` new keys; registry |
| 1.2 | Decomposition 2 at the registered contrast (already computed: format +11.55, rules +1.99, judges −0.49) added to the registry and to Figure 2(b) or a new row | O5, M2 | registry, figure |
| 1.3 | Effect share of **normalized** advantages: mean of per-group shares over groups with nonzero variance, split by all-valid and mixed groups and, if the rollouts allow, by training step; null baseline from the reward constants and tier frequencies | O2, O13, S8 | new `reward_signal_normalized` keys |
| 1.4 | Training-Evaluator effect given validity with bootstrap CIs (from the scored files) next to the held-out effect | O6 | new keys |
| 1.5 | Minimum detectable effect for E\|V per operator and contrast | O7, B8 | new keys |
| 1.6 | SHN: strict metric without SPLADE; E\|V within topic-overlap bins; effect rate among all rule-passing outputs | O8, S7 | new keys |
| 1.7 | Holm adjustment over the E\|V family | O9 | table |
| 1.8 | Paired E\|V on prompts where both models produce valid outputs; trimming bounds | O10 | new keys |
| 1.9 | Question-level cluster bootstrap with 195 questions (replacing the 585-prompt "question" sensitivity) | O23 | new keys |
| 1.10 | Three-seed t-based random-effects interval (df = 2) as a sensitivity check | M6 | table |
| 1.11 | Format failures of the original model: lenient re-parse and truncation count, **if raw completions are stored** (to be checked; nothing re-generated) | O16 | count |
| 1.12 | Checkpoint-selection sensitivity, **only if** replication outputs exist for non-selected checkpoints (to be checked; no new generation) | O4 | optional |
| 1.13 | Yield per dollar and per judge call from the cost ledgers | M9 | table |
| 1.14 | Design-effect estimate for the annotation power analysis from the replication data; state GRPO seed pooling | M10 | `annotation_power.json` |
| 1.15 | Audit extension: check strings drawn inside figures against the figure CSVs, or remove them (including the unbacked "A0 itself had 6") | M16, M11 | audit script |

Estimated effort: about 2–3 days of CPU-only work. No new data is generated.

### WP2. Writing (after WP1, so that the text uses final numbers)

| Priority | Changes | Resolves |
|---|---|---|
| 1 (correctness) | Correct the checkpoint-selection statement; describe the R0 effect rules exactly ("non-abstention" for partial; "contains the alternate" for conflict); state that F and D are shared with the reward; "no evaluation *model* is used in training" plus the shared instrument components | O3, O4, O5, O24 |
| 1 | Replace the Decomposition 1 headline with the stratified split (pooled as secondary); remove "share > 1"; reword RQ4 / C3 and §8 per S8 | O1, O2 |
| 1 | Qualify the SHN result (exploratory, uncorrected, retrieval displacement, topic-overlap caveat); for conflicting evidence, RQ3 cannot separate "not learned" from "not measurable"; add the proxy-mismatch explanation | O6–O9 |
| 2 | Thorne et al.: add their human evaluation; soften the derivation; rate-decomposition citation (verify first); add verified missing work (AdvGRPO, "Better Policies, Worse Verifier Audits", Yin 2026); correct ReGENT, Confundo, SAW, Rainbow and Longpre sentences | O11, O12, O14, M3 |
| 2 | Training exposure (< 1 epoch) in §5 and in the scope sentence; GRPO details (loss type, ε, group scaling, masking, evaluation decoding 0.7 / 0.95) | O15, M5 |
| 2 | Appendix J: precedence rule for D1 and D2 (the protocol's rule, or a fourth outcome) | O22 |
| 2 | Ethics: the SHN retrieval gain, a release policy, an IRB determination; drop "weak at changing an Evaluator's answer" or give rates | O25, M17 |
| 3 | Reproducibility appendix (prompts, settings, model versions and dates, data source, matcher definitions, availability statement); external timestamping of the pre-registrations | O17, O18 |
| 3 | De-jargon (studies named by purpose, one ID mapping table, define XR2 and G1–G4); terminology table; RQ → answer table; scope statement in three places only | O20, M13, M15 |
| 3 | Figures regenerated at final width (≥ 7 pt, no footers); Figure 6(b) split; reference the RL-P4R9 figure; table unit fixes | O21, M11, M12 |
| 3 | Repairs wording (M1); RL-P3b not independent (M7); judge properties (M8) | M1, M7, M8 |
| 4 | Abstract: choose a variant ([PAPER3_ABSTRACT_VARIANTS.md](PAPER3_ABSTRACT_VARIANTS.md)), updated with the WP1 numbers | M14 |

Anonymization (O19) waits until the venue is chosen, but the third-person citation of Paper 1 can be made now.

### WP3. Independent human annotation (after manuscript review; separate approval)

- The 606-item validity-only study is unchanged in design. Package:
  [PAPER3_UNDERGRADUATE_ANNOTATION_PACKAGE.md](PAPER3_UNDERGRADUATE_ANNOTATION_PACKAGE.md).
- The primary estimand Δ_F already weights operators equally, so it is consistent with the stratified view in O1.
- Before the study:
  - approve the package;
  - settle the IRB determination;
  - fix the D1 / D2 precedence (O22);
  - estimate the design effect (WP1.14);
  - set the final sampling seed and exclude the Appendix G prompts.
- Resolves S3, S4 and S5 (rule and judge error rates; semantic validity).

### WP4. Additional experiments (not approved; not recommended before submission)

| Item | Would resolve | Cost class |
|---|---|---|
| Constrained-decoding plus rule-aware rejection-sampling baseline | P2 (pricing "RL buys compliance") | Bedrock judges (paid) + GPU generation |
| Longer GRPO training (RL-P4b) or alternative normalizations (GDPO, batch) | O15, P5 | GPU + paid judges |
| Re-running held-out Evaluator replies to store text for re-labeling | O3 | paid inference |

Recommendation: state these as limitations. The paper's claims, once revised, do not depend on them.

## 3. Items that need author decisions

1. Approve WP1 (CPU-only analyses) and its order. 1.1–1.3 come first.
2. Primary estimand for Decomposition 1: stratified (recommended) or pooled, with the other one secondary.
3. Title: keep it or narrow it (M18).
4. The case-sampling seed for Appendix G (proposed 2467373847;
   [PAPER3_REPRESENTATIVE_CASE_SAMPLING_PLAN.md](PAPER3_REPRESENTATIVE_CASE_SAMPLING_PLAN.md)).
5. The annotation package, including two proposed changes to the D109 protocol:
   - constructed training and qualification items;
   - exclusion of the Appendix G prompts from the annotation frame.
6. Venue (this determines the length, template and anonymization steps).
