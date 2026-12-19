# Paper 3 — Novelty assessment (D108)

**Basis:** the verified review ([PAPER3_LITERATURE_REVIEW.md](PAPER3_LITERATURE_REVIEW.md), 132 works) and the
matrix ([PAPER3_RELATED_WORK_MATRIX.md](PAPER3_RELATED_WORK_MATRIX.md)). Keys refer to
[paper3_references.bib](paper3_references.bib).

**Rule (CLAUDE.md, author's instruction):** no "first" claim unless the literature supports it. The search was broad
but not exhaustive, so even the items marked "not found" below are written with "to our knowledge" and never as
"first". The recommended wording is final only after the author's review.

## 1. Summary

| | Count |
|---|---|
| Candidate claims assessed | 14 |
| Ruled out: prior work already shows it | 7 |
| Narrowed: mechanism known; Paper 3 adds a quantification in a new setting | 4 |
| Not found in the verified literature ("to our knowledge" wording) | 3 |

**Overall position.** Paper 3 is an **empirical study**, not a method paper:
- Its method (an RL / GRPO-trained generator of RAG failure evidence) has direct precedents.
- Most of its individual phenomena (reward-component dominance, zero-variance groups, RL narrowing toward what the
  base model already does, evaluator disagreement, order sensitivity, weak transfer of proxy selection) are known in
  other settings.
- What appears new is the **measurement design and the decomposition** that brings these together for failure-evidence
  generation:
  - an exact split of the held-out yield gain into validity and effectiveness given validity;
  - the stage-wise location of the validity gain;
  - the link to the tier structure of the within-group reward variance;
  - all evaluated with held-out judges, Evaluators and retrievers, pre-registered gates, and the nulls reported.

**Effect on the approved title and narrative.** None. The title makes no novelty claim. F1–F4 stand as findings. The
introduction's contribution list must be worded as in §4.

## 2. Claim-by-claim assessment

### Ruled out (prior work exists; do not claim)

| # | Candidate claim | Prior work | Verdict |
|---|---|---|---|
| R1 | First RL- or GRPO-trained generator of RAG failure / adversarial evidence | `xi2026riprag` (RIPRAG, Findings ACL 2026), `huang2026vertox` (VerTox, EMNLP 2026), `song2025silent` (ReGENT, Findings ACL 2025), `liu2026inference` (CREEP / MA-GRPO, preprint) | **ruled out.** Position against RIPRAG, the closest work: it trains a generator of wrong-answer documents with RL from black-box feedback. Its ablation shows GRPO-style group normalization doing much worse than its batch normalization |
| R2 | First RL-trained generator of evaluation or test data that makes models fail | `thorne2024increasing` (PPO question generator, LLM answerability judges, human evaluation), `perez2022red`, `hong2024curiosity`, `zhao2025diverct`, `liu2025spice`, `lee2026learning`, `wang2025coevolving` | **ruled out.** Thorne et al. also report that invalid items dominate, a precursor of F1's validity theme; cite it |
| R3 | First to show that generated misleading / conflicting evidence changes LLM answers, or to validate it behaviorally | `zou2025poisonedrag`, `xie2024adaptive`, `pan2023risk`, `wu2024clasheval`, `ming2025faitheval`, `su2024conflictbank` | **ruled out** |
| R4 | First to distinguish validity from adversarial effectiveness | `kiela2021dynabench`, `sung2025your` (AdvScore), `li2025autobencher` | **ruled out** as a distinction. Paper 3's contribution is the decomposition, see N1 |
| R5 | First to show that evaluators or models disagree on which inputs cause failures, or that adversarial selection on one model transfers poorly | `phang2022adversarially`, `bartolo2020beat`, `zeng2025worse` (RAGuard, cross-model κ 0.65–0.79), `samvelyan2024rainbow`, `gao2023scaling` | **ruled out.** Contrast with strong-transfer results (`zou2023universal`): optimized suffixes are not natural-language evidence |
| R6 | First to show order sensitivity, non-determinism or matcher dependence of LLM evaluation | `liu2024lost`, `wang2024large`, `shi2024judging`, `atil2024nondeterminism`, `yagubyan2026coin`, `kamalloo2023evaluating`, `dahal2026prevented`, `souly2024strongreject` | **ruled out** |
| R7 | First to show that RL improves single-sample performance while best-of-N of the base model remains competitive | `yue2025does`, `gui2024bonbon`, `beirami2025theoretical`, `brown2024large`, `gao2023scaling` | **ruled out** as a phenomenon. Paper 3's GRPO@4 vs base@8 at matched sample budget is an instance |

### Narrowed (mechanism known; Paper 3 quantifies it in a new setting)

| # | Claim | Prior work | Allowed wording |
|---|---|---|---|
| Q1 | Reward-signal imbalance (F2): the validity tier carries ≥ 97% of within-group reward variance; the effect term carries 0.3–1.8% | `liu2026gdpo` (GDPO: summed rewards collapse; the easier reward is maximized regardless of weights; recommends gating), `he2026saw` (per-component variance diagnosis), `razin2024vanishing`, `razin2025what` (low reward variance teaches poorly), `yu2025dapo`, `le2026noprompt`, `he2026advantage` (zero-variance groups) | "Consistent with analyses of reward variance (Razin et al.) and multi-reward GRPO (GDPO; SAW), we quantify, for a validity-gated tiered reward in failure-evidence generation, how within-group variance divides across tiers." Never "we identify" or "we discover" |
| Q2 | Zero-variance groups are frequent (12–37% of groups by operator) | DAPO, RL-ZVP, ACR, Foster et al. | reported as a measurement, citing DAPO |
| Q3 | The validity gain lies in format and rule-based checks, with the judge stage flat (D108) | `xin2025surrogate` (format and length terms dominate early GRPO), `singhal2024long` (RL gains explained by length), `shao2025spurious` | "As in other RL settings where easy surface criteria dominate early gains (Xin et al.; Singhal et al.), the validity gain is concentrated in the format and rule-based stages." The stage-wise measurement is Paper 3's own, but the pattern is not new |
| Q4 | Effectiveness labels for generated RAG evidence are Evaluator-specific and order-sensitive; held-out selection recovers little of the in-sample headroom (F3) | R5, R6 sources; `stroebl2026limits`, `huang2025best` (imperfect verifiers bound best-of-N) | "We measure, for RL-generated RAG failure evidence, …"; cite RAGuard and Phang et al. as the closest precedents |

### Not found in the verified literature (allowed with "to our knowledge")

| # | Claim | Search result | Allowed wording |
|---|---|---|---|
| N1 | An exact decomposition of an RL generator's held-out yield gain into validity and effectiveness given validity, with confidence intervals and held-out judges, Evaluators and retrievers | not found. RIPRAG, VerTox, ReGENT and Thorne et al. report end-task success, not this split. Yue et al. split pass@1 vs pass@k, a different decomposition | "To our knowledge, prior work on RL-trained failure or adversarial generators has not separated the yield gain into validity and effectiveness given validity." Avoid "first" |
| N2 | A validity-stage split (format / deterministic rules / judges) showing that the judges' acceptance of rule-passing outputs did not change | not found | only as part of N1, as a measurement detail; no separate novelty claim |
| N3 | The combination: the tier structure of the training-group reward variance linked to the held-out decomposition, under pre-registered gates, with the formal null and inconclusive outcomes of two repair attempts reported | not found as a combination; each element has precedents | "This combination of analyses lets us …"; frame it as a contribution of evidence, not of method |

## 3. Contrary or qualifying evidence the paper must address

| Source | What it means for Paper 3 | Where to address it |
|---|---|---|
| `zou2025poisonedrag`: ASR ≥ 0.9 across 8 LLMs | generated wrong-answer evidence can be highly effective. Paper 3's lower effectiveness must be explained by setup differences (5 passages per question, the question prepended, substring scoring, effectiveness-filtered generation), not presented as a general limit | §2, §8 |
| `zou2023universal`, `angell2026jailbreak`: strong attack transfer | weak transfer is not universal | §8, one sentence |
| RIPRAG's normalization ablation (group vs batch normalization) | supports F2's mechanism but suggests a remedy Paper 3 did not test (batch-level normalization) | §7, §10 implications |
| `liu2026gdpo`: gating the easier reward is the recommended fix | Paper 3's R0 is already gated, and validity still dominates. This qualifies GDPO's remedy for this setting, but Paper 3 did not run GDPO; state it, do not claim GDPO would fail | §7 |
| `agrawal2026gepa`: prompt evolution beats GRPO with far fewer rollouts | non-RL alternatives are strong. Paper 3's prompt-optimization baselines (RL-P3b) are limited, and GEPA itself was not run | §2, §10 |
| Rainbow Teaming: the abstract reports high transferability; the body reports judge-specific gains | cite both, never only the convenient half | §2 |
| D108: SHN effect given validity +5.0 [1.0, 9.2] (strict, @1) | contrary evidence within Paper 3: effectiveness did improve for the retrieval-based operator | §6 / §8; Figure 3b caption |

## 4. Recommended contribution statements (for the introduction)

Replace the D107 contribution list with:
1. **An empirical evaluation** of GRPO for generating RAG failure evidence across three operators and three seeds,
   with held-out judges, Evaluator and retrievers and a pre-registered primary endpoint (+6.78 pp
   valid-and-effective yield at best-of-4 vs best-of-8).
2. **A decomposition** of the yield gain into validity and effectiveness given validity, and of the validity gain
   into format, rule-based and judge stages. It shows that the gain is a validity gain located in the format and
   rule stages, with no improvement detected in effectiveness given validity for the two Evaluator-based operators.
   To our knowledge, this split has not been reported for RL-trained failure or adversarial generators.
3. **A reward-signal analysis** that quantifies, for a validity-gated tiered reward, the share of within-group
   variance carried by each tier. It is consistent with known reward-variance and multi-reward GRPO effects (Razin
   et al.; GDPO; SAW) and explains why effectiveness was hard to learn under the tested reward.
4. **A measurement study** of behavioral effectiveness for generated RAG evidence: cross-Evaluator agreement,
   order sensitivity and held-out selection transfer, which extends evidence previously reported for judges and
   adversarial sets (Phang et al.; RAGuard) to this setting.
5. **Pre-registered tests of two repairs** (matcher refinement, controlled generation), reported with their formal
   negative and inconclusive outcomes.

## 5. Wording rules for the manuscript

- Never: "first", "novel method", "we discover", "we identify for the first time", "RL cannot optimize
  effectiveness", "RL does not improve effectiveness", "equivalent", or "reward hacking" (Paper 3 shows no
  significant drop in the true target; Skalse et al.'s definition is not met).
- Use: "to our knowledge", "we quantify", "consistent with", "in this setting", "under the tested reward designs".
- §2 Related work must cite at least: RIPRAG, VerTox, ReGENT, CREEP (method precedents); Thorne et al., CRT, SPICE
  (RL data generators); PoisonedRAG, ConflictBank, FaithEval (generated evidence and its behavioral validation);
  GDPO, SAW, Razin et al., DAPO (reward signal); Phang et al., RAGuard, Gao et al. (transfer and agreement); Yue et
  al., Gui et al. (RL vs best-of-N); GEPA (prompt optimization vs RL).

## 6. Limits of this assessment

- **Coverage.** The search was not exhaustive: DBLP and Semantic Scholar were blocked for part of the session, and
  citation graphs were not followed. A citation-graph pass from RIPRAG, Thorne et al. and GDPO is recommended before
  submission.
- **Depth.** 110 of the 132 entries are [V-abs]. A detail outside an abstract can exist without the review seeing it.
  N1–N3 depend on such absences, which is why they are worded "to our knowledge".
- **Recency.** Work appearing after 2026-12-19 is not covered. Re-run the search before submission.
