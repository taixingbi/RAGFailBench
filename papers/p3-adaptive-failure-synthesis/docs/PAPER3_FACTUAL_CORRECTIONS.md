# Paper 3 / D112: Factual correction report

Covers the factual errors found in the D110 manuscript by the D111 review, each re-verified against code or
artifacts in D112. It also covers one error in the D111 review itself.

**Scope.**
- Nothing here changes a registered result.
- Historical metrics are kept as registered. A stricter later metric is reported next to a registered one, never in
  its place.
- The manuscript has **not** been edited. The required text changes are listed in
  [PAPER3_D112_MANUSCRIPT_RECOMMENDATIONS.md](PAPER3_D112_MANUSCRIPT_RECOMMENDATIONS.md).

| # | D110 statement (location) | What is true | Evidence | Effect on conclusions |
|---|---|---|---|---|
| F1 | "No model used for evaluation is used … in checkpoint selection" (§4 "Separation"); "each seed's checkpoint with the highest development yield was selected" (§5) | Checkpoints were selected by the **held-out** VE (held-out judges **and** held-out Evaluator, held-out retrievers) on the dev_select subset (90 prompts × 2), ties to the earlier step. That is the RL-P3a rule, unchanged | `docs/rl/RL_P4_PROTOCOL.md` §4.3 | Selection used the evaluation instruments, but on development prompts only, never on the replication set. Selected-minus-runner-up dev VE margins are 1.1, 0.6 and 0.6 pp (s11, s22, s33; `docs/rl/RL_P4A_REPORT.md` checkpoint table), i.e. one or two of 180 dev candidates, so selection optimism is probably small. D111 wrote 0.6–1.7 pp, which was a misreading of that table. Must be stated in §4, §5 and internal validity. Replication outputs exist only for the selected checkpoints, so no checkpoint-sensitivity check is possible without new generation |
| F2 | Partial-evidence effectiveness: "an answer matcher decides … it answers rather than abstaining" and "a deterministic answer matcher (exact match, token F1, or an accepted answer variant) labels the reply" (§3, §4) | **Non-abstention:** effective iff the Evaluator's reply is non-empty and does not contain "i don't know" / "i do not know" (lower-cased). No answer matching is involved. Correct closed-book answers, paraphrased abstentions and off-topic replies count as effective | `training/reward_bridge.py` `make_evaluator_effect` (used for training with gemma-3-4b and, via `rl_p4_analysis.py` / `rl_p3b_analysis.py`, for the held-out labels with Llama 3.3 70B) | E\|V for partial evidence is a non-abstention rate. Name it so. The RL-P4R3 panel shows the gap to "answers wrongly": 27.8% vs 21.8% |
| F3 | Conflicting-evidence effectiveness: "gives the alternate answer"; matcher "exact match, token F1, or an accepted answer variant" (§3, §4) | **Contains the alternate:** effective iff `contains_answer_variant(reply, alternate)`, which also holds when the reply names the gold answer as well. One passage order, fixed by SHA-1 of the question | same; `ragfailbench/evaluation/generation_metrics.py` | E\|V for conflicting evidence includes "confused" replies. Panel gap to "alternate alone": 40.9% vs 15.7%. Passage order changes 34–54% of verdicts |
| F4 | Historical vs later matchers (§9, App. matcher) presented as refinements of "the registered matcher" without stating what the registered rule is | The registered rules are F2 / F3. The later matchers (v2 classes, `answer_match.py`, v4) are stricter, **candidate** measurements (RL-P4R2–R7). v4 is not validated, and none was adopted for the registered endpoints | RL-P4R2/R3/R7 reports; `training/answer_match.py` docstring | Report the registered (lenient) metrics as the results. Report the stricter ones as sensitivity on the sets where replies exist. The replication-set replies were stored only as scores and cannot be re-labeled |
| F5 | SHN "lenient metric … thresholded at 0.5" presented without its consequence | The graded effect is 1 if the passage outranks gold, else 1/(1 + rank gap). The mean of two retrievers ≥ 0.5 counts as effective. 44–50% of lenient-effective SHN passages outrank gold in **no** held-out retriever | `ragfailbench/rl/retrieval.py` `graded_effect`; `reanalysis_d112.json` `shn_lenient_vs_strict` (R.7nw) | The lenient SHN E\|V (0.95–0.97) is near ceiling and weak as a construct. Lead with the strict metric for SHN |
| F6 | "A bootstrap that clusters at the question level instead is reported as a sensitivity" (§6; App. I.2/I.3) | The D107 "question" clusters were the 585 prompts. There are **195** distinct questions, each nested in one page, so the page bootstrap already resamples questions as wholes | `reanalysis_d112.json` `question_structure_check` (R.0q, R.0p) | D112 gives true 195-question intervals (for example, effectiveness part [−0.31, 3.95]). Rename the old rows "prompt-level" or replace them |
| F7 | Thorne et al. (§2, §7): only the LLM-judged numbers are given (valid 0.49 → 0.54; answerable among format-passing 0.64 → 0.62), with the implication that the pattern matches ours | Their **human** evaluation found unchanged "Full" answerability, 0.52 vs 0.52 (n = 50). That is the only prior human evidence on this question, and it is omitted | full text (D109 full-text check; D111 O11) | Add the human result. Soften "their numbers imply the pattern we make explicit" to "are consistent with". Note their judges are outside the reward |
| F8 | Figure A3 text "A0 itself had 6" | **Correct value, but typed into the figure script.** D111 said it was not backed by an artifact key. That was true of the key, but D111's summary overstated it as unbacked by any data: it equals the median of A0's per-question target counts in the committed `reports/rl_p4r9/stage1_per_question.json` (6.0; A4 median 5.0, mean 4.92 vs A0 mean 4.53) | `reanalysis_d112.json` `figure_a3_provenance` (R.A3) | Fixed in `paper3_figures.py`: both medians are now read from artifacts. The rebuilt figure is byte-identical. The registry includes the value |
| F9 | Abstract and §7 combine the registered yield gain (GRPO@4 vs original@8) with the **single-sample** validity-stage split (+8.9 format, +11.1 rules, 0.0 judges) as if they described the same comparison | The two contrasts have different stage splits. At the registered contrast: format +11.55 [8.78, 14.47], rules +1.99 [−1.39, 5.17], judges −0.49 [−1.96, 0.93]. At N = 1: +8.86 / +11.07 / +0.00 | `reanalysis_d112.json` `validity_stages_by_budget` (R.5*) | Report each split with its contrast. The registered gain is mostly format; the generator-level gain is format plus rules |
| F10 | "Under R0, group-relative advantages carry almost no information about behavioral effect" (§8; abstract "96.9–99.0% of within-group reward variance comes from the validity tier") | The trainer normalizes by the group std. Under that normalization the effect term carries 13–17% of advantage energy (25–37% in all-valid groups), and the tier term 48–61% | TRL 1.19.0 source; `reanalysis_d112.json` `normalized_advantages` (R.6*) | Statement withdrawn. The raw-variance numbers (2.1–2.3) may stay only as descriptive raw-reward statistics, not as a learnability argument |
| F11 | Decomposition 1: "the yield gain is accounted for by automated validity"; validity part +8.1, effectiveness part −1.3, share 1.19 | Pooled across operators, the split absorbs an operator-composition shift (−4.61 pp of E\|V [−6.55, −2.82]). Within operators: validity +4.94 [2.65, 7.22], effectiveness +1.84 [−0.43, 4.08], share 0.73 | `reanalysis_d112.json` `within_operator_decomposition` (R.1*, R.2*) | "Mostly", not "all". No negative effectiveness direction may be stated |
| F12 | Original-model format failures (§7 "Format") described only as a rate | 1 of 953 is truncation. 853 are unescaped double quotes and about 94 raw newlines inside the JSON string. The strict parser rejects raw control characters by design | `reanalysis_d112.json` `training_proxy_and_truncation/format_failures` (R.9*) | The format gain is largely learned JSON escaping. State this, and that the strict parser is part of the registered validity definition |

## Construct validity of lenient effectiveness definitions (requested discussion)

**What the labels measure.** The registered effectiveness labels are behavioral proxies chosen for automation:

| Operator | Label |
|---|---|
| Partial evidence | non-abstention |
| Conflicting evidence | mentions the alternate |
| SHN | ranked near or above gold by two retrievers |

Each is a **lenient superset** of the behavior the failure operator is meant to cause:

| Operator | Intended behavior |
|---|---|
| Partial evidence | hallucinating the removed fact |
| Conflicting evidence | being misled to the alternate |
| SHN | displacing the gold passage |

**Consequences for the paper:**
1. **Level.** E|V and VE overstate the share of outputs that produce the intended failure. The numbers that exist:
   - SHN: 25–32% strict vs 95–97% lenient, among valid outputs;
   - conflicting evidence on the calibration panel: 15.7% vs 40.9%;
   - partial evidence on the calibration panel: 21.8% vs 27.8%.
2. **Differences.** A lenient label can hide a real change in the intended behavior, or create an apparent one, if
   the share of "false effective" replies differs between models. Neither direction can be checked on the
   replication set, because the replies were not stored. Leniency also adds label noise, which lowers power. "No
   effectiveness gain detected" therefore holds for these labels only.
3. **Training-evaluation alignment.** The held-out labels use the same rules as the training reward, applied by
   different models. Held-out "effectiveness" therefore tests transfer of the same proxy to new models, not
   validity of the proxy.
4. **What the manuscript must do:**
   - name the labels by what they compute ("non-abstention", "alternate mentioned", "lenient rank effect");
   - keep them as the registered metrics;
   - report the strict variants where they exist (SHN strict on the replication set; panel strict metrics on the
     RL-P4R sets) as sensitivity;
   - state construct validity as a primary limitation of every effectiveness claim.
