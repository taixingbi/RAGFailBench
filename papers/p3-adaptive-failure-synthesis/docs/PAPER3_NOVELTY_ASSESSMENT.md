# Paper 3 — Novelty assessment (D109; supersedes the D108 version, which is kept in Git as e238bfd)

**Basis:**
- the verified review ([PAPER3_LITERATURE_REVIEW.md](PAPER3_LITERATURE_REVIEW.md); 156 works, all matched to their
  arXiv or DOI record);
- the D109 full-text verification and citation-graph search
  ([PAPER3_LITERATURE_FULLTEXT_D109.md](PAPER3_LITERATURE_FULLTEXT_D109.md));
- the matrix ([PAPER3_RELATED_WORK_MATRIX.md](PAPER3_RELATED_WORK_MATRIX.md)).

Keys refer to [paper3_references.bib](paper3_references.bib).

**Rules:**
- No "first" claim.
- Priority is never claimed only because a search found no equivalent study.
- Where nothing equivalent was found, the wording is "to our knowledge", and it names what was checked: full texts of
  the closest works, plus a backward and forward citation search of about 660 records from six seeds.

## 1. What changed in D109

| Item | D108 | D109, after full text and the citation graph |
|---|---|---|
| Positioning | RL failure generator + findings | **empirical decomposition of what RL improves**; the generator is the testbed |
| (a) validity × effectiveness-given-validity split of an RL generator's held-out gain | not found (abstract-level) | **not found in full text** of RIPRAG, VerTox, ReGENT, CREEP, Confundo, Thorne et al., SPICE, or in the citation graph |
| (b) validity gain located in format / rule stages | not found | **pattern implicit in prior data.** Thorne et al.'s Tables 2 and 5 imply that their PPO validity gain came from the rule critics while LLM-judged answerability stayed flat (lead-verified, our derivation). The stage-level pattern is therefore not claimed as new; only the explicit decomposition with CIs is |
| (c) tier-wise reward-variance share | mechanism known (GDPO, SAW) | **the analysis type is also known** (MO-GRPO, DARA, CONCUR, TAG); only the specific measurement in this setting is Paper 3's |
| (d) held-out evaluation | not assessed separately | **partly done** (Confundo: unseen retrievers and generator LLMs for a GRPO RAG poisoner; VerTox; AdvGRPO); held-out validity judges are not found |
| GDPO and R0 | "R0 already gated as GDPO recommends" | **wrong, corrected**: GDPO gates the easy reward on the hard one, and R0 gates the hard effect term on the easy validity tier |

## 2. Claim-by-claim assessment

### Ruled out (prior work exists; do not claim)

| # | Candidate claim | Prior work | Verdict |
|---|---|---|---|
| R1 | First RL- or GRPO-trained generator of RAG failure / adversarial evidence | `xi2026riprag`, `huang2026vertox`, `song2025silent`, `liu2026inference`, `hu2026confundo` | **ruled out.** Present the generator as the testbed |
| R2 | First RL-trained generator of evaluation or test data | `thorne2024increasing`, `perez2022red`, `hong2024curiosity`, `zhao2025diverct`, `liu2025spice`, `lee2026learning` | **ruled out** |
| R3 | First behavioral validation of generated misleading evidence | `zou2025poisonedrag`, `xie2024adaptive`, `su2024conflictbank`, `ming2025faitheval` | **ruled out** |
| R4 | First to distinguish validity from adversarial effectiveness | `kiela2021dynabench`, `sung2025your`, `li2025autobencher`; Thorne et al. report the valid count next to accuracy on valid items | **ruled out** as a distinction |
| R5 | First to show evaluator disagreement or weak transfer of adversarial selection | `phang2022adversarially`, `zeng2025worse`, `samvelyan2024rainbow` (judge-specific overfitting; ≈ 50% transfer), `gao2023scaling` | **ruled out** |
| R6 | First to show order sensitivity, non-determinism or matcher dependence | `liu2024lost`, `wang2024large`, `atil2024nondeterminism`, `dahal2026prevented`, `kamalloo2023evaluating` | **ruled out** |
| R7 | First to show RL single-sample gains with a competitive base best-of-N | `yue2025does`, `gui2024bonbon`, `brown2024large` | **ruled out** |
| R8 | First held-out evaluation of an RL-trained RAG adversarial generator | `hu2026confundo` (unseen retrievers and generator LLMs), `huang2026vertox` (other rankers, out-of-domain sets) | **ruled out** |
| R9 | First observation that RL gains in a data generator come from rule compliance rather than semantic quality | implicit in `thorne2024increasing` (Tables 2 and 5); related: `xin2025surrogate`, `singhal2024long`, `abhinav2026scrutinizing` | **ruled out** as a phenomenon |

### Narrowed (known mechanism; Paper 3 measures it in this setting)

| # | Claim | Prior work | Allowed wording |
|---|---|---|---|
| Q1 | Reward-signal learnability: ≥ 97% of within-group variance from the validity tier; effect term 0.3–1.8% | `liu2026gdpo`, `he2026saw`, `ichihara2025mogrpo`, `zheng2026make`, `leng2026concur`, `li2026multireward`, `razin2024vanishing`, `razin2025what`, `xi2026riprag` (qualitative), `yu2025dapo` | "Consistent with analyses of reward variance and multi-reward GRPO (Razin et al.; GDPO; MO-GRPO; DARA; CONCUR), we measure, for a validity-gated tiered reward in failure-evidence generation, the share of within-group reward variance carried by each tier." Do not imply a new analysis method |
| Q2 | Zero-variance groups 12–37% by operator | DAPO, RL-ZVP, ACR, DARA (active-group density) | reported as a measurement |
| Q3 | Cross-Evaluator reproducibility of effectiveness for generated RAG evidence | R5, R6 sources | "We measure, for RL-generated RAG failure evidence, …" |
| Q4 | Held-out validity judges combined with a held-out Evaluator and retrievers | Confundo, VerTox (no held-out validity judges) | describe as a protocol feature, not a contribution claim |

### Supported with qualified wording (not found after full text and citation graph)

| # | Claim | Evidence of absence (scope) | Allowed wording |
|---|---|---|---|
| N1 | An exact decomposition of an RL generator's held-out yield gain into validity and effectiveness given validity, with CIs | absent in the full texts of the nine closest works; CREEP has precondition × conditional metrics but does not split its RL gain; Thorne et al. report the components side by side without combining or decomposing them; nothing in the six-seed citation graph | "To our knowledge, prior RL-trained RAG failure and adversarial generators report end-task success without separating validity from effectiveness given validity (we checked the full texts of …)." Never "first" |
| N2 | An **explicit** stage-level decomposition (format / rules / judges) of an automated-validity gain, with seed and page CIs, held-out judges and three operators | the pattern is implicit in Thorne et al.'s numbers; no work states or tests it | "We make explicit a pattern that can also be read from earlier reported numbers (Thorne et al., 2024): …" |
| N3 | Linking the tier-wise reward signal to the held-out decomposition, under pre-registered gates, with formal null and inconclusive outcomes | each element has precedents; the combination was not found | frame it as a contribution of evidence |

## 3. Contrary or qualifying evidence to address in the paper

| Source | Implication | Where |
|---|---|---|
| `zou2025poisonedrag`: ASR ≥ 0.9 across 8 LLMs | generated evidence can be highly effective; explain Paper 3's lower effectiveness by setup (5 passages, the question prepended, substring scoring, effectiveness-filtered generation) | §2, §8 |
| `hu2026confundo`: GRPO poison transfers to unseen retrievers and LLMs | RL can produce transferable effect, with substring success and degenerate repetition. This contrasts with Paper 3's flat evaluator-based effectiveness under validity constraints; a likely reason is that Confundo has no validity requirement | §2, §8 |
| `huang2026vertox`: RL gains are retrieval-rank gains under transfer | parallels Paper 3's SHN (retrieval-based) result; supports scoping the null to evaluator-based operators | §8 |
| `xi2026riprag`: group normalization fails (ASR 0.72 vs 0.17 on NQ) | a remedy Paper 3 did not test (batch normalization) | §9, §11 |
| `liu2026gdpo`, `leng2026concur`: gating direction matters | R0 gates the hard term on the easy one; GDPO and CONCUR address the reverse case. Paper 3 cannot say whether their remedies would help here | §9 |
| `agrawal2026gepa`: prompt evolution beats GRPO | non-RL alternatives are strong; Paper 3's prompt-optimization baselines are limited | §2, §11 |
| `abhinav2026scrutinizing`: GRPO RAG generators game reference-free judges | supports not reading automated gains as semantic gains; motivates the human protocol | §7 |
| `samvelyan2024rainbow`: "highly transferable" (abstract) vs ≈ 50% transfer and judge overfitting (body) | cite both halves | §2 |
| Paper 3's own SHN strict result, +5.0 [1.0, 9.2] | effectiveness did improve for the retrieval-based operator at one sample | §8 |

## 4. Recommended contribution statements

These are the D109 outline's contributions; this section is the reference wording:
1. A decomposition of what RL improves in RAG failure generation: held-out yield = automated validity × effectiveness
   given validity. To our knowledge this split is not reported by the RL-trained RAG failure generators we read in
   full.
2. An explicit stage-level decomposition of automated validity (format, rules, judges) with CIs. It makes explicit a
   pattern that is implicit in earlier reported numbers, and it comes with a pre-registered human protocol for
   semantic validity.
3. A tier-wise measurement of reward-signal learnability, consistent with the multi-reward GRPO literature.
4. A measurement of cross-Evaluator reproducibility of behavioral effectiveness for generated RAG evidence.
5. Pre-registered tests of two repairs, with formal negative and inconclusive outcomes.

## 5. Wording rules

- Never use "first", "novel method", "we discover", "for the first time" or "reward hacking" (Paper 3 shows no
  significant drop in a true target), and never present the automated-validity gain as a semantic-validity gain.
- Use "to our knowledge (we checked …)", "we make explicit", "we measure", "consistent with", "under the tested
  configurations".
- §2 must cite RIPRAG, VerTox, ReGENT, CREEP and Confundo (testbed precedents); Thorne et al. (an implicit stage
  pattern); GDPO, MO-GRPO, DARA, CONCUR, SAW and Razin et al. (reward signal); Phang et al., RAGuard and Rainbow
  Teaming (transfer); Yue et al. and Gui et al. (best-of-N); GEPA.

## 6. Limits of this assessment

- **Coverage.**
  - Citation graph: one hop from six seeds, plus one extra hop on Confundo.
  - Forward citations of recent seeds are few (VerTox 0, Thorne 6).
  - Venues of many 2026 preprints are unconfirmed, so they are cited as preprints.
- **Depth.** 17 works were read in full: 10 by passes F and G, 7 in the citation graph. The rest are at abstract
  level.
- **Excluded pending verification:**
  - "A Gated Bonus Is Not a Free One" (Zenodo; abstract seen via OpenAlex only), which is relevant to (c);
  - two works known only from references.

  Read them before submission.
- **Recency.** Re-run the forward search on RIPRAG, Confundo and GDPO before submission.
