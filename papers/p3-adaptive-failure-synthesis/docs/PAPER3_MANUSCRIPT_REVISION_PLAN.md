# Paper 3 — Manuscript revision plan

**D107 update:**
- The author approved the title "Learning to Generate RAG Failures: Validity Gains and Behavioral Effectiveness
  Limits of Reinforcement Learning", the four-finding narrative and the main / appendix split.
- The structure in §3 is superseded by [PAPER3_MANUSCRIPT_OUTLINE.md](PAPER3_MANUSCRIPT_OUTLINE.md).
- The §5 rule "commit the decomposition and figure sources before submission" is done.

A plan only. The manuscript is not rewritten yet; `paper/` is empty. Evidence:
[PAPER3_CLAIM_EVIDENCE_MATRIX.md](PAPER3_CLAIM_EVIDENCE_MATRIX.md). Terminology (D105): generator, evaluator,
validity judge, answer matcher, reward function.

## 1. Title

**Current working titles:**
- `README.md`: "Adaptive Failure Data Synthesis for RAG Evaluation via Contextual Bandits and Reinforcement
  Learning". **Obsolete.** The bandit direction stopped at P2 (Gate 2 not met) and is at most an appendix.
- `docs/rl/RESEARCH_PLAN.md`: "Learning to Generate Valid RAG Failures: Reinforcement Learning for Automated Failure
  Injection". Accurate for the validity result, but silent on the effectiveness findings, which are now half of the
  paper.

**Candidate under review:** "Learning to Generate RAG Failures: Validity Gains and Behavioral Effectiveness Limits
of Reinforcement Learning".

| Aspect | Assessment |
|---|---|
| Fit with the evidence | Good. It names both halves: a confirmed validity gain and an effectiveness result that was not achieved |
| "Learning to Generate RAG Failures" | Broad. Scope (one 7B generator, Wikipedia, three operators) must be stated in the abstract |
| "Limits" | Slightly strong. The evidence shows limits **under this reward and evaluator configuration**: a ceiling for conflict, inconclusive for partial. It does not show a general limit of RL. Acceptable if the abstract says "in our setting"; "Challenges" or "What … learns" is safer |
| "Behavioral" | Matches the paper's term "behavioural effectiveness". Choose US or UK spelling once (the repository uses UK; the title uses US) |

**Three proposals:**

1. **"Learning to Generate RAG Failures: Validity Gains and Behavioral Effectiveness Limits of Reinforcement
   Learning"** (the candidate, kept).
   - **Positioning:** a balanced empirical paper; positive and negative halves carry equal weight.
   - **Best for:** a main-track empirical venue that values careful negative results.
2. **"What Does Reinforcement Learning Learn When Generating RAG Failures? Validity, Not (Yet) Behavioral
   Effectiveness"**
   - **Positioning:** analysis-first; the question frames the reward-learnability diagnosis as the main
     contribution.
   - "(Yet)" signals the configuration-specific, partly inconclusive nature of the effectiveness result.
   - **Best for:** an analysis or findings track.
3. **"Valid but Not Misleading: Reward Learnability Limits in Reinforcement Learning for RAG Failure Generation"**
   - **Positioning:** a methodological warning for benchmark builders: RL optimises what the reward measures
     reliably.
   - **Risk:** it understates the positive multi-seed result.
   - **Best for:** an evaluation or benchmark venue, or a workshop.

**Recommendation:** option 1, with "Limits" kept only if the abstract scopes it; otherwise use option 2. Either way:
- the abstract states the scope (one generator, one corpus, three operators, LLM evaluators, no independent human
  labels);
- RL-P4R9 is called inconclusive.

## 2. Research questions (for the introduction)

| RQ | Question | Answered by |
|---|---|---|
| RQ1 | Does GRPO improve the yield of valid, effective failure evidence over the base generator and best-of-N filtering, reproducibly across seeds? | RL-P3a (NO-GO, motivating), RL-P3b, RL-P4a |
| RQ2 | Which part improves: validity or behavioural effectiveness? | decomposition (post hoc), RL-P4a diagnostics |
| RQ3 | Is the effectiveness reward learnable: does it carry within-group contrast, agree across evaluators, and survive held-out selection? | RL-P4R, RL-P4R2–R4, RL-P4R8 |
| RQ4 | Can better measurement (matchers, reward R1) or more varied candidates (controlled generation) recover a reproducible effectiveness signal? | RL-P4R5–R7, RL-P4R9 |

## 3. Manuscript structure

**Target length:** main paper about 9 pages plus appendices. **Main-paper rule:** only pre-registered results and the
minimal post-hoc decompositions needed to read them. Development history goes to the appendices.

| § | Section | Content | Evidence | Main / appendix |
|---|---|---|---|---|
| 1 | Introduction | the need for valid **and** effective RAG failure data; why RL; RQ1–RQ4; summary of findings; contributions | — | main |
| 2 | Related work | RL-trained adversarial document generators (RIPRAG, CREEP / MA-GRPO); red teaming with RL and diversity (CRT, DiveR-CT); prompt optimisation vs RL (GEPA); synthetic RAG failure benchmarks; LLM-judge reliability. No novelty claim before the review is completed | `docs/rl/LITERATURE_REVIEW.md` (to be completed and verified) | main |
| 3 | Failure generation formulation | operators (conflict, partial, SHN); the five components (generator, evaluator, validity judge, answer matcher, reward); validity vs behavioural effectiveness; abstention is never a failure | REWARD_DESIGN, operator definitions | main |
| 4 | Objectives and evaluation design | the training reward R0 (tiers, weights); training-time vs held-out evaluation models (disjoint families); VE, strict VE; best-of-N protocol; data splits and isolation; pre-registration practice; statistics (page-cluster and hierarchical bootstrap) | RL-P3b / RL-P4 protocols | main |
| 5 | GRPO methodology | Qwen2.5-7B + LoRA, GRPO (DAPO loss), 200 steps, β, G; checkpoint selection on dev; compute and cost | `GRPO_TRAINING_DESIGN.md`, configs | main (details in an appendix) |
| 6 | Results I — validity gains | the RL-P3a NO-GO (one paragraph); RL-P3b registered result; **RL-P4a multi-seed main table**; best-of-N curves; per operator; strict SHN; the validity / effect decomposition | Claims 1.1–1.9, 3.1 | main |
| 7 | Results II — reward learnability and cross-evaluator reproducibility | validity share of variance; the effect term; cross-evaluator agreement and order effects; training vs held-out evaluator; selection vs random; dependence on reward structure (R_sep, offline) | Claims 2.x, 3.2–3.8 | main |
| 8 | Results III — measurement repairs and candidate generation | matcher sensitivity (conflict invariant, partial sensitive); RL-P4R7 confirmation (no gain for conflict, inconclusive for partial); same-panel oracle vs held-out selection; diversity; **RL-P4R9, inconclusive**, with all the required qualifiers | Claims 4.x, 5.x | main |
| 9 | Limitations and negative findings | see [PAPER3_LIMITATIONS.md](PAPER3_LIMITATIONS.md); short form in the main text | — | main |
| 10 | Implications for RL-based failure generation | validate the effect target before optimising it (evaluator agreement, human-validated matcher); separate validity and effect objectives; budget for variance; best-of-N remains a strong baseline | synthesis | main |
| A | Pre-registration ledger | every protocol, its commit, gate and outcome, and deviations | DECISION_LOG | appendix |
| B | Bandit and generator-screening study (P2) | Gate 2 not met; best single generator vs Paper 1's generator | P2 report | appendix (or drop) |
| C | RL-P3a / RL-P3b details | arms, B01 prompt optimisation, RL-P3a explore → RL-P3b hypothesis; the D073 single-cache re-analysis | reports | appendix |
| D | Matcher development v2 → v4 and AI-assisted validation | RL-P4R2, RL-P4R5, RL-P4R6, RL-P4R7 matcher results; why v4 is not validated | reports | appendix |
| E | Reward component audits | duplicate-reward noise from `type_correctness`, preservation, diversity, R1 components | RL-P4R4 / R5 audits | appendix |
| F | Evaluator panel diagnostics | reference reliability, Fleiss κ by definition, position bias, closed-book probe (confounded) | RL-P4R, RL-P4R2–R4 | appendix |
| G | Candidate diversity and strategy analysis | RL-P4R4 diversity, RL-P4R8 strategies and η² | reports | appendix |
| H | RL-P4R9 protocol, power analysis and full stage-1 tables | arms, templates, gates, power (planned vs realised) | protocol, results | appendix |
| I | Compute, cost and reproducibility | GPU hours, Bedrock spend, model versions, seeds, artifact index, interpreter note | ledgers | appendix |

## 4. Contributions (for §1)

1. A pre-registered, multi-seed evaluation of GRPO for generating RAG failure evidence. Training-time scoring
   models and held-out evaluation models come from disjoint families.
   - **Finding:** +6.8 pp VE over best-of-8 filtering at best-of-4 (95% CI 3.6–10.0), reproducible across three
     seeds.
2. Evidence that the gain is driven by validity, and an explanation of why: under a tiered reward, validity
   explains 97–99% of within-group reward variance.
3. A reward-learnability analysis of behavioural effectiveness:
   - low cross-evaluator agreement for conflict evidence;
   - order sensitivity;
   - a training evaluator unrelated to the held-out one;
   - in-sample oracle headroom that largely fails to transfer to held-out selection.
4. Pre-registered negative and inconclusive tests of three repairs (matcher revision, alternative reward R1,
   controlled strategy generation). Insufficient evidence is kept separate from evidence of no meaningful
   improvement.
5. Practical recommendations for building RL-trained failure generators for evaluation data.

None of these is claimed as a "first". RL-trained generators of RAG-breaking documents exist (RIPRAG, CREEP), and
the novelty of the validity-gated, held-out-evaluated design is still unverified (§2 must be completed).

## 5. Writing rules for the revision

- Report every number with its phase, n, CI and status (PR / PH; DEV / HO); use the wording in the claim matrix.
- **Main text:** VE results use RL-P4a. RL-P3b is reported as registered (+5.90), with the D073 re-analysis
  (+6.41) in a footnote.
- **Never present** the same-panel oracle as an achievable gain, AI-assisted agreement as "accuracy against human
  labels", or RL-P4R9's A4 as a successful intervention.
- **Before submission,** commit as artifacts:
  - the validity / effect-given-valid decomposition (Claims 1.3, 1.4, 3.1);
  - every figure source.

  No manuscript number may come only from markdown.
- **Apply the wording corrections** in the consolidation §7: ≤ 2.8%, 34–55%, "no better than chance", calibration
  only, 7.7%, the hacking and strict-metric definitions.
- **Use the new terminology** throughout: "evaluator", "evaluator panel", "cross-evaluator agreement". The figure
  labels in the existing analysis scripts still say "reader" (frozen outputs), so build new figures for the paper.

## 6. Sequence (after the author's review)

1. Approve the title and the structure.
2. Complete and verify the literature review: the items marked [M] and a fresh search.
3. Commit the missing analysis artifacts (CPU, $0) and build the figures and tables
   ([PAPER3_FIGURE_TABLE_PLAN.md](PAPER3_FIGURE_TABLE_PLAN.md)).
4. Draft §§3–8 from the claim matrix, then §§1, 2, 9, 10.
5. Internal review against the claim matrix: every number traced to an artifact.
