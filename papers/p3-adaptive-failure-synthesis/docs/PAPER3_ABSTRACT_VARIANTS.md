# Paper 3 — Abstract variants (D111; for author approval)

**D112:** O1 is resolved. The author made the within-operator split primary, so the pooled numbers in the three
variants below are superseded:

| Quantity | Pooled (superseded) | Within-operator (D112) |
|---|---|---|
| Validity part | +8.1 | +4.94 [2.65, 7.22] |
| Effectiveness part | −1.3 | +1.84 [−0.43, 4.08], inconclusive |

Also:
- the stage split must be stated per contrast;
- the "96.9–99.0% of reward variance" sentence must be replaced (normalized effect share 13–17%).

A registered replacement passage is in
[PAPER3_D112_MANUSCRIPT_RECOMMENDATIONS.md](PAPER3_D112_MANUSCRIPT_RECOMMENDATIONS.md) §2. The variants will be
updated after the author reviews D112.

The master manuscript keeps its current abstract (about 290 words) until the author approves a replacement.

**Pending objection O1 ([PAPER3_REVIEWER_OBJECTIONS.md](PAPER3_REVIEWER_OBJECTIONS.md)).** All three variants
still use the D110 pooled Decomposition 1 numbers (+8.1 / −1.3 pp). If the author adopts the operator-stratified
split (revision plan WP1.1), replace that sentence with: "Within operators, most of the gain (about +4.9 pp) is
attributable to automated validity; the effectiveness-given-validity part (about +1.8 pp) is inconclusive." The
final numbers and intervals come from the registry after WP1.1. Likewise, the stage split is quoted "at one sample"
(O5). Every
number below is one the D110 audit already checks against its artifact; the claim IDs are given after each variant.
Word counts (by `wc -w` on the text block): 143, 194 and 247, each within 10 words of its target.

Every variant keeps:
- the central contribution (decomposing what RL improves);
- the registered result and both decompositions;
- the scoped effectiveness result, with the retrieval-based exception;
- the scope limitation;
- the absence of independent human validation.

## Variant 150 (143 words)

<!-- V150 -->
Reinforcement learning (RL) is used to train generators of failure-inducing evidence for retrieval-augmented
generation (RAG), but end-task gains do not show what the generator learned. We decompose the held-out gains of a
GRPO-trained generator (Qwen2.5-7B, three seeds, three failure operators). The pre-registered yield of valid and
effective outputs rises by 6.8 pp [3.6, 10.0]. An exact post hoc decomposition attributes +8.1 pp to automated
validity and −1.3 pp [−3.9, +1.4] to effectiveness given validity. The single-sample automated-validity gain
(+19.9 pp) lies in format (+8.9) and deterministic rule compliance (+11.1); held-out LLM judges' acceptance of
rule-passing outputs was unchanged. No reproducible effectiveness improvement was detected for the two
Evaluator-based operators; a retrieval-based operator improved under a strict metric. The reward carried little
effectiveness signal. Semantic validity was not assessed by independent human annotators. Conclusions are specific
to the tested reward, operators, models and configurations.
<!-- /V150 -->

IDs: 1.1, 1.1ci, 1.3d, 1.3e, 1.3eci, 1.3, 1.10a, 1.10b, 1.10c.

## Variant 200 (194 words)

<!-- V200 -->
Reinforcement learning (RL) is increasingly used to train generators of failure-inducing evidence for
retrieval-augmented generation (RAG). Reported end-task gains do not show whether a generator learned to produce
more valid failures, more effective ones, or outputs that pass automated checks. We study this with a GRPO-trained
generator (Qwen2.5-7B with LoRA, three seeds) for conflicting evidence, partial evidence and semantic hard
negatives, evaluated by judges, an Evaluator and retrievers unused in training. The pre-registered yield of valid
and effective outputs rises by 6.8 pp [3.6, 10.0] at best-of-4 against the original best-of-8. An exact post hoc
decomposition attributes +8.1 pp to automated validity and −1.3 pp [−3.9, +1.4] to effectiveness given validity.
The single-sample automated-validity gain of +19.9 pp lies in format compliance (+8.9) and deterministic rule
compliance (+11.1); held-out LLM judges contribute 0.0 pp [−1.0, +1.0]. For the two Evaluator-based operators, no
reproducible effectiveness improvement was detected; for the retrieval-based operator, a strict metric shows
+5.0 pp [1.0, 9.2]. Under the tested reward, 97–99% of within-group reward variance came from the validity tier.
Semantic validity has not been assessed by independent human annotators. Conclusions are specific to the tested
reward, operators, models and configurations.
<!-- /V200 -->

IDs: 1.1, 1.1ci, 1.3d, 1.3e, 1.3eci, 1.3, 1.10a, 1.10b, 1.10c, 1.10cci, 3.1ss, 3.1ssci, 2.1c, 2.1s (shown as
97–99%: 96.9% and 99.0% rounded to whole percent).

## Variant 250 (247 words)

<!-- V250 -->
Reinforcement learning (RL) is increasingly used to train generators of adversarial or failure-inducing evidence
for retrieval-augmented generation (RAG). Reported end-task gains do not show whether a generator learned to produce
more valid instances of a failure, more behaviorally effective ones, or outputs that pass automated checks more
often. We study this question with a generator trained by group relative policy optimization (GRPO; Qwen2.5-7B with
LoRA, three seeds) for conflicting evidence, partial evidence and semantic hard negatives, evaluated by judges, an
Evaluator and retrievers not used in training. The pre-registered endpoint is met: the yield of valid and effective
outputs rises by 6.8 pp [3.6, 10.0] at best-of-4 against the original model's best-of-8. An exact post hoc
decomposition attributes +8.1 pp [5.3, 10.9] to automated validity and −1.3 pp [−3.9, +1.4] to effectiveness
conditional on validity. A second decomposition locates the single-sample automated-validity gain of +19.9 pp in
format compliance (+8.9) and deterministic rule compliance (+11.1); held-out LLM judges contribute 0.0 pp
[−1.0, +1.0]. No reproducible effectiveness improvement was detected for the two Evaluator-based operators; for the
retrieval-based operator, a strict metric shows +5.0 pp [1.0, 9.2] at one sample. Under the tested reward, the
validity tier carried 97–99% of within-group reward variance, and Evaluator-based effectiveness labels agreed poorly
across Evaluators. Neither of two pre-registered repair tests produced a confirmed improvement. Whether the
automated-validity gain reflects semantic validity has not been tested with independent human annotation. Our
conclusions are specific to the tested reward, operators, models and configurations.
<!-- /V250 -->

IDs: as Variant 200, plus 1.3dci.

## Notes for the author

- **What each version drops.** The 150-word version drops the operator names, the judge interval, the SHN interval
  and the repairs. The 200-word version drops the repairs and the cross-Evaluator sentence. The 250-word version
  keeps everything except the "do not show that RL cannot …" clause, which the introduction carries.
- **Recommendation:** Variant 250 for the master manuscript (closest to the current abstract) and Variant 200 for
  most ML/IR venues. Variant 150 only where a hard 150-word limit applies.
- **Wording after a human study:** replace the semantic-validity sentence with the one prepared for the outcome
  (Appendix J, Table 9). Nothing else changes.
