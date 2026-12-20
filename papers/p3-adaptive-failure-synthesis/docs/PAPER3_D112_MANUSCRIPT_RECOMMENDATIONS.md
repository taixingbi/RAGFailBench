# Paper 3 / D112: Revised manuscript recommendations (for author review; nothing applied)

**Baseline.** The D110 manuscript (`paper/`, commit 488d25d) is unchanged.

**Order of work once you approve:**
1. Apply these recommendations to a working copy of the manuscript.
2. Register every new number before it enters the text. The D112 numbers are already registered as `R.*`.
3. Re-run the manuscript audit.

Items from the D111 writing plan (WP2) that D112 does not affect still apply:
- O12–O25 and M1–M18 in [PAPER3_REVIEWER_OBJECTIONS.md](PAPER3_REVIEWER_OBJECTIONS.md);
- see [PAPER3_REVISION_PLAN.md](PAPER3_REVISION_PLAN.md).

## 1. Framing and title

- **Title.** Keep it, as you decided.
- **Central message.**
  - "What RL learns" becomes: *mostly automated validity, especially at the generator level*. Most of that is format
    (JSON escaping) and deterministic rules; the held-out judges add nothing.
  - *No change in effectiveness is detected under lenient automatic labels*, even though the effect term did carry
    a non-trivial share of the normalized training advantage.
  - Semantic validity is untested.
- **Language to drop:**
  - "accounted for by validity";
  - "share > 1";
  - "effectiveness decreased" or a "−1.3 pp effectiveness part" as a direction;
  - "advantages carry almost no information about effect".
- **Pre-registered vs post hoc.** In §6, §7 and the abstract, state once and explicitly that:
  - the registered endpoint is the pooled VE difference;
  - every decomposition is post hoc and explanatory.

## 2. Abstract (replace D110 sentences 4–7; keep everything else until you choose a variant)

Proposed replacement, all values registered (R.*):

> The pre-registered endpoint is met: the yield of valid and effective outputs rises by 6.8 pp [3.6, 10.0] at
> best-of-4 against the original model's best-of-8. In a post hoc decomposition within failure operators, most of
> this gain is automated validity (+4.9 pp [2.7, 7.2]); the change in effectiveness given validity is
> inconclusive (+1.8 pp [−0.4, 4.1]). Comparing single samples, the gain is almost entirely automated validity
> (+10.7 of +11.0 pp), located in format compliance (+8.9 pp) and deterministic rule compliance (+11.1 pp), with
> no contribution from held-out LLM judges. Pooling operators instead would suggest an effectiveness loss, which is
> an artifact of operator composition. Under the trainer's group normalization the effect term carried 13–17% of
> the advantage signal, so the absence of a detected effectiveness gain is not explained by a missing signal; the
> effectiveness labels are lenient automatic proxies with poor cross-Evaluator agreement.

The three D111 abstract variants must be updated with these numbers before you choose one. Their O1 caveat is now
resolved.

## 3. Section-by-section changes

| Section | Change | Source |
|---|---|---|
| §1 Introduction, contributions | C3 / RQ4: replace "the yield gain is accounted for by automated validity" with the within-operator statement above. Replace the learnability contribution with "we measure the effect term's share of the group-normalized advantage and find it non-trivial (13–17%)". Do not claim that the reward starves the effect | report §1, §2 |
| §3 Problem | Define the effectiveness labels exactly: non-abstention (partial); alternate mentioned (conflicting); lenient rank effect (SHN, with the strict variant). Add Eq. for the within-operator split and the composition term | F2, F3, F5; report §1.1 |
| §4 Framework, "Separation" | Replace "No model used for evaluation is used … in checkpoint selection" with the exact rule: held-out VE on dev_select (90 prompts × 2); margins 0.6–1.1 pp; never the replication set | F1 |
| §4 Evaluators | Delete "a deterministic answer matcher (exact match, token F1, or an accepted answer variant)". Describe the R0 rules and say the held-out labels reuse them with different models | F2–F4 |
| §5 RL method | Add the trainer facts: TRL 1.19.0, group-std normalization with ε = 1e-4, dapo token-mean loss, one on-policy pass, truncation masking, β = 0.02, < 1 epoch (800 of 1,647 training prompts). Correct the checkpoint paragraph | report §2.1; F1 |
| §6 Design | Name the primary explanatory analysis (within-operator, equal weights; pooled secondary). Replace "question-level" with the 195-question bootstrap. List the weight sensitivity | report §1.1–1.2; F6 |
| §7.1 Decomposition 1 | Rewrite around TR1/TR2 and figR1. Report both contrasts. Explain the Simpson-type reversal in two sentences and give the composition term. Retire the share 1.19. State that the SHN ΔE\|V interval excludes 0 only on the lenient metric | report §1.2–1.4 |
| §7.2 Decomposition 2 | Report the stage split per contrast (TR3/figR2). Add the budget/selection explanation and the JSON-escaping finding. Note the s33 heterogeneity in rules | report §3 |
| §7.3 Conditional effectiveness | "No change detected", with the construct-validity caveat. Never "decreased". Put the strict SHN result first for SHN | report §1.4, §4 |
| §8 Learnability | **Rewrite.** Main measure: normalized advantage energy shares (TR4, figR3) and component removal (TR5). Keep the raw SS shares as one descriptive sentence. Remove "carry almost no information". New interpretation: a non-trivial but proxy-based, sparse (partial) and noisy (judge confidence) effect signal did not yield a detected held-out effectiveness gain; no causal attribution | report §2 |
| §8, offline reward variants | The D110 comparison (R1 / normalized objectives "raise the effect share to 22–55%") contrasted shares with the raw R0 share. **Before reuse, recompute R0 and the variants with the same normalized measure** (CPU, existing RL-P4R3 rollouts), or drop the sentence | report §2.4 |
| §9 Reproducibility / matcher | Present the stricter matchers as later candidate measurements, sensitivity only, not adopted; the registered metrics stay | F4 |
| §10 Discussion | New paragraph: lenient labels as upper bounds; why "no gain detected" is label-specific; the format gain is JSON escaping (a cheap constrained-decoding baseline would likely remove it; not tested) | factual report, construct validity |
| §11 Threats | Add checkpoint selection with the held-out instruments (dev only). Add operator composition as a threat to pooled conditional metrics. Add construct validity of the effect labels as the first threat to every effectiveness claim | F1, report §1.3, §4 |
| §2 Related work | Add Thorne et al.'s human evaluation (0.52 vs 0.52, n = 50). Soften "their numbers imply the pattern" | F7 |
| Appendix | Add: within-operator weight sensitivity; per-seed rows; question-cluster rows; normalized-advantage details (group kinds, step bins, seeds, interactions); format-failure taxonomy; SHN lenient-vs-strict; Appendix G from `appendix_g_cases.md` | TR1–TR5, JSON |
| Figure 3 | Replace (a) with figR1 (per-operator ΔE\|V vs pooled; within vs pooled split with composition). Replace (b) with figR2 or add it, so each contrast has its own stage split | figR1, figR2 |
| Table 4 / Figure A2 (reward signal) | Replace with TR4 / figR3 (raw vs normalized). Add TR5 | TR4, TR5, figR3 |
| Figure A3 | No visible change; the text is now artifact-backed | F8 |

## 4. Claims that must not appear in the revised manuscript

- "The yield gain is (entirely) accounted for by automated validity." Use "mostly" with the within-operator numbers.
- "Effectiveness given validity decreased / fell / is negative."
- Any validity share above 1.
- "Group-relative advantages carry almost no information about behavioral effect."
- "The effect was not learned because the reward gave it no signal."
- "Question-level bootstrap" for the 585-prompt rows.
- "No evaluation model was used in checkpoint selection."
- "Answer matcher (exact match / F1)" as the description of the registered effect rules.
- The single-sample stage split presented as the decomposition of the registered gain.

## 5. Open items that need your decision

1. **Effectiveness part at the registered contrast.** Report +1.8 [−0.4, 4.1] as "inconclusive" (recommended), and
   mention the three-seed t interval [0.3, 3.4] only in the appendix with its caveat.
2. **§8 offline variants.** Recompute them on the normalized basis (CPU, about half a day; recommended), or delete
   the sentence.
3. **Abstract.** Use the §2 replacement inside the current abstract, or update one of the three D111 variants.
4. **Annotation.** The estimand is unchanged. Before execution:
   - IRB determination;
   - you contact Professor Ding (your step);
   - fix the annotation sampling seed;
   - re-run the power analysis on the frame with the Appendix G exclusion.
5. **Venue.** Deferred until the revised contribution statements exist, as you decided.
