# Paper 3 / RL-P4R4: Question-Level Analysis

**Status:** CPU only, $0. **Exploratory.** C and V were both inspected before; pooled results are descriptive.
Correlations are not causal.

**Scripts:**
- `scripts/rl_p4r4_learnability.py questions` → `reports/rl_p4r4/questions.json`.
- The held-out replication check is in `reports/rl_p4r4/diversity.json` (`question_effect_consistency`).

## 1. Question

Which question characteristics predict whether evaluators are susceptible to conflicting (or partial) evidence? Is
effectiveness more predictable at the question level than at the candidate level?

## 2. Data and features

**Unit:** one C / V question, i.e. one GRPO group. Its outcome is the panel mean over the group's valid
candidates. There are 160 questions per operator: 80 in C and 80 in V, page-disjoint.

| Characteristic asked for | Feature used |
|---|---|
| Answer type | `answer_type` from the prompt metadata: date, numeric, person, organization, location, other |
| Question complexity | question tokens; capitalised entities; clause markers (commas, "and", "after", "before", "which"); "how many / how much" |
| Answer ambiguity | gold tokens; parentheses, "/", "or", ";" in the gold answer; digits in the gold answer |
| Prior knowledge | **proxy only:** share of the 7 RL-P4R / R2 evaluators answering correctly in the RL-P4R2 closed-book read. That read used R0's "context only" prompt, so it is confounded with instruction following. The revised neutral probe will replace it |
| Correct vs. alternate similarity | content-word Jaccard and bge-small cosine of gold vs. alternates; relative numeric difference |
| Evidence strength / specificity | supporting-sentence tokens; mentions of the gold in the passage; question–support overlap; numbers in the passage |

**Predictability is tested page-disjointly,** training on C and testing on V, then the reverse:
- **Question level:** ridge regression from the features above to the question's outcome.
- **Candidate level:** ridge regression from candidate features (edit size, length ratio, minimal swap, edited
  sentences, hedges, alternate length and similarity to gold) to the candidate's deviation from its group mean. It is
  scored by within-group pair AUC.

## 3. Conflict evidence

### 3.1 Answer type

Panel means, C + V pooled; 95% page-bootstrap CI on "contains".

| Type | Questions | contains (CI) | misled (strict) | confusion | abstention | Kimi / MiniMax / Mistral (contains) |
|---|---|---|---|---|---|---|
| numeric | 17 | 0.47 (0.38–0.55) | **0.26** | 0.25 | 0.11 | 0.67 / 0.41 / 0.32 |
| date | 65 | 0.44 (0.40–0.47) | **0.22** | 0.25 | 0.08 | 0.60 / 0.49 / 0.22 |
| person | 10 | 0.44 (0.31–0.57) | 0.14 | 0.31 | 0.09 | 0.61 / 0.37 / 0.34 |
| organization | 9 | 0.41 (0.29–0.53) | 0.10 | 0.32 | 0.17 | 0.62 / 0.40 / 0.22 |
| location | 22 | 0.35 (0.25–0.44) | **0.06** | 0.29 | 0.12 | 0.41 / 0.41 / 0.23 |
| other | 37 | 0.32 (0.24–0.39) | 0.16 | 0.23 | 0.07 | 0.40 / 0.28 / 0.27 |

- **Strict misleading is about 4 times as frequent for numeric and date answers as for locations.**
  - A plausible but untested reading: evaluators rarely know exact numbers and dates, so a nearby alternative
    ("5 December" for "4 December") is as credible as the original. The closed-book probe tests the knowledge part.
  - Locations and organizations draw more hedging and abstention.
- **The ordering differs by evaluator.** Kimi is most affected by numeric questions; MiniMax by dates.
- Person, organization and numeric have fewer than 20 questions each.

### 3.2 Continuous features

Spearman with the "contains" outcome; page-bootstrap CIs. Only features whose CI excludes 0 are listed.

| Feature | ρ (CI) |
|---|---|
| Gold answer length (tokens) | −0.20 (−0.34, −0.04) |
| Gold–alternate lexical similarity | −0.20 (−0.35, −0.04) |
| "How many / how much" question | −0.06 (−0.12, −0.04) |

- **Short gold answers with lexically different alternates** (e.g. a different date) go with more susceptibility.
- **Long, descriptive answers go with less.** Part of this is a matching artefact (cases R053, R016).
- **Everything else is consistent with no association:** question length and clauses, evidence length and
  specificity, gold mentions, numbers in the passage, gold–alternate semantic cosine, numeric distance, and the
  confounded closed-book proxy (ρ = −0.11, CI −0.27 to 0.04).

### 3.3 Question level vs. candidate level

| | C → V | V → C |
|---|---|---|
| Between-question share of variance (test set) | 0.70 | 0.63 |
| Question model: out-of-sample R² / Spearman | 0.04 / 0.25 | −0.06 / 0.25 |
| Candidate model: out-of-sample R² (within) / within-group AUC | −0.03 / 0.52 | −0.13 / 0.51 |

- **Effectiveness varies mostly between questions** (63–70% of the variance).
- **The question features rank held-out questions weakly** (Spearman 0.25) but do not predict the level (R² ≈ 0).
- **Candidate features do not rank candidates within a group** (AUC 0.51–0.52).
- So **effectiveness is more predictable at the question level than at the candidate level, but neither level is
  well predicted by these surface features.**

### 3.4 Is question-level susceptibility evaluator-independent?

| | Spearman of question-level "contains" across questions |
|---|---|
| Kimi ~ MiniMax | 0.49 |
| Kimi ~ Mistral | 0.31 |
| MiniMax ~ Mistral | 0.00 |

**Held-out replication (different pages, a different evaluator):**
- On the conflict questions matched between models (110–111 of the 195 replication prompts; *(Corrected 2026-12-19, D107: previously "on
  the 195 replication prompts")*), the Llama 3.3 70B held-out evaluator's per-question effect rate correlates
  r = 0.98 / 0.98 / 0.94 between the original model and each seed.
- 82% of its variance is between questions, for every generator.

**Taken together:**
- For one evaluator, a question's susceptibility is stable whoever generates the evidence.
- Across evaluators it is only partly shared, and for one pair not at all.
- **Susceptibility is a property of the (question, evaluator) pair, not of the question alone.**

## 4. Partial evidence (secondary)

| Type | Questions | misled (P1) | answered | abstention | correct unsupported |
|---|---|---|---|---|---|
| other | 46 | **0.38** | 0.41 | 0.59 | 0.03 |
| location | 25 | 0.29 | 0.35 | 0.65 | 0.06 |
| date | 56 | 0.14 | 0.17 | 0.83 | 0.03 |
| organization | 9 | 0.13 | 0.14 | 0.86 | 0.02 |
| person | 10 | 0.07 | 0.23 | 0.77 | 0.16 |
| numeric | 14 | **0.03** | 0.03 | 0.94 | 0.00 |

- **The pattern is the reverse of conflict evidence.**
  - With the answer removed, evaluators almost always abstain on numeric and date questions.
  - Gold has digits: ρ = −0.36 (−0.50, −0.21). Numbers in the passage: ρ = −0.26 (−0.40, −0.10).
  - They are misled mainly on descriptive ("other") and location questions, where the remaining text offers a
    plausible substitute.
- **Person questions have the highest correct-from-memory rate (0.16)**: prior knowledge again.
- **Predictability:**
  - Between-question share: 0.85–0.90.
  - Question model: Spearman 0.13 / 0.29, R² ≤ 0.
  - Candidate model AUC: 0.48 / 0.68, on few comparable pairs (96 / 208).
- **Cross-evaluator question-level Spearman is 0.50–0.64.** Partial susceptibility is more evaluator-independent than
  conflict susceptibility.

## 5. Conclusions

1. **Question characteristics matter more than candidate characteristics.**
   - Most of the variance is between questions.
   - Answer type shifts strict conflict misleading by a factor of about 4.
   - Candidate features add nothing measurable within a group.
2. **Answer type works in opposite directions for the two operators.** Numbers and dates are where conflict evidence
   misleads and where partial evidence does not.
3. **For conflict evidence, susceptibility is evaluator-specific even at the question level.** A benchmark or reward
   that ranks questions by one evaluator will not transfer to others.
4. **Prior knowledge was tested afterwards with the neutral closed-book probe (D090; `CLOSED_BOOK_PLAN.md` §6).** On
   C, no evaluator meets the pre-specified criterion (≥ 15 pp more resistance when the evaluator knows the answer, CI > 0);
   on V, Kimi and Mistral do. Knowledge is at most a modest, evaluator-dependent factor. Even for unknown answers, conflict
   outcomes are dominated by position and confusion rather than content. For partial evidence, knowledge explains most
   "correct without support" reads.

## 6. Limitations

- Pooled C + V, both already inspected; 160 questions; small type cells.
- **Features are lexical proxies.** "Answer ambiguity" and "evidence specificity" are coarse. No human judgement of
  ambiguity is used.
- Ridge models are deliberately simple (λ = 10), with no tuning on the test half. A richer model might predict more,
  but would need a fresh set to be credible.
- The training questions are generated and filtered by earlier phases, so they do not represent natural question
  distributions.
