# Paper 3 — Undergraduate annotation package (D111; approved in D112; NOT in use)

**D112:** the author approved the package and both protocol changes:
- constructed (invented) training and qualification items;
- exclusion of the Appendix G prompts, now fixed as the 16 ids in `reports/paper3/appendix_g_manifest.json`.

The 606-item validity-only design stays preferred, and the estimand is unchanged by the D112 re-analysis.

Annotation remains the **final** research step, after manuscript revision. Before any recruitment:
- an NJIT IRB determination;
- the author contacts Professor Ding (the author's step; nobody has been contacted);
- fix the annotation sampling seed;
- re-run `paper3_annotation_power.py` with the exclusion applied.

**Status:**
- Nothing in this package has been used.
- No annotator has been recruited, no label collected, no money spent.
- No sampling seed is final.

**Design:** the preferred 606-item validity-only design
([PAPER3_HUMAN_ANNOTATION_PROPOSAL.md](PAPER3_HUMAN_ANNOTATION_PROPOSAL.md), Option 2). The design, estimands,
weights and decision rules D0–D4 are unchanged.

**Recruitment (planned, after manuscript review):** the author intends to ask Professor Xiaoning Ding (NJIT) to
help recruit undergraduate annotators. Nothing has been requested yet.

The package has two parts, which must never be mixed:

| Part | Audience | May mention models, training, conditions, automated verdicts? |
|---|---|---|
| **I. Coordinator guide** (§1–§8) | study coordinator, adjudicator, recruiting faculty member | yes |
| **II. Annotator materials** (§9–§13) | annotators only | **no**: Part II is written to be blind and is given verbatim |

---

# Part I — Coordinator guide (not shown to annotators)

## 1. What the study measures (one paragraph)

The study asks whether generated "failure" passages are correct instances of their failure type, judged by
people. Two text generators are compared. Their passages were already labeled by automatic checks: format, rules
and LLM judges. The study estimates, among outputs that parse, the share that humans judge semantically valid, for
each generator (the primary estimand Δ_F). It also estimates how often the automatic rules and judges disagree with
humans (D4). Annotators never learn that two generators exist, which one wrote an item, or what the automatic checks
said.

## 2. Pre-conditions before anything starts

1. **Author approval** of this package, the final sampling seed, the budget and the annotator rate.
2. **Human-subjects determination.** Ask the NJIT IRB (or the institution that pays the annotators) whether paid
   annotation of non-personal text by students needs review or an exemption determination. Record the answer in the
   decision log. Do not recruit before it is recorded.
3. **Payment route** agreed with the recruiting department. Annotators must be paid hourly, not per item, so that
   speed is not rewarded.
4. **Sample drawn and frozen.** The sample is drawn with the approved seed by a committed script, its hash recorded,
   and the Appendix G prompt ids excluded.
5. **Analysis script committed** before any label exists.

## 3. Roles and independence requirements

| Role | Count | Requirements |
|---|---|---|
| Annotator | 2 (plus 1 reserve, who takes the qualification) | undergraduate; fluent English reading; not an author, not in the author's research group, no access to the repository or the manuscript; no prior exposure to Paper 3 or RAGFailBench |
| Adjudicator | 1 | an advanced undergraduate or graduate student, or a staff member, independent in the same sense. Sees both labels and notes, never the automated verdicts or the model |
| Coordinator | 1 | runs logistics and answers questions about the instructions only. Never discusses specific items. Must not be the author if possible; if it is the author, the author does not see any label before the sheets are locked |

Rules for annotators:
- work alone, with no discussion of items with anyone, including the other annotator;
- no AI assistants, chatbots, translation tools or web search;
- no access to the other annotator's sheet;
- report any contact about items to the coordinator.

The recruiting faculty member helps find candidates only, and does not see items or labels.

## 4. Workload and schedule (estimates from `reports/paper3/annotation_power.json`)

| Activity | Annotator time | Notes |
|---|---|---|
| Reading the instructions and worked examples (§11) | 45 min | before the qualification test |
| Qualification test (§5) | 30–40 min | 24 constructed items |
| Pilot (30 real items from the frame, outside the main sample) | 45–60 min | checks agreement and instructions only; the labels are discarded |
| Main sample: 606 items × about 1.5 min | about 15 h | split into sessions of at most 90 min, with a break every 45 min |
| **Total per annotator** | **about 17 h** | the power analysis uses 16.9 h |
| Adjudicator | about 4 h | disagreements and "unsure" items, assumed about 20% |
| Person-hours, whole study | about 38 h | 37.8 in the power analysis |
| Cost at the assumed $25–45 per hour | about $950–1,700 | replace with the agreed undergraduate rate before approval |

Suggested calendar: two to three weeks, with 5–6 sessions per week per annotator. Items are delivered in randomized
blocks of 50, in a different random order for each annotator.

## 5. Training, qualification and pilot: kept separate from the evaluation sample

| Stage | Source of items | Purpose | Kept? |
|---|---|---|---|
| Worked examples (§11) | **constructed** by the coordinator, about invented places and organizations; not from any model output | teach the criteria | no labels collected |
| Qualification test | **24 constructed items** (8 per task type) whose answers are unambiguous by design; answer key written and reviewed before use (§8) | screen annotators | the score is kept; the items are not study data |
| Pilot | 30 real items drawn with the study seed from the same frame, **disjoint from the 606** | check agreement (D0 pilot rule) and the clarity of the instructions | labels discarded |
| Main sample | the 606 drawn items | estimation | yes |

Changes relative to the D109 protocol, both for author approval:
- Worked examples and qualification items are constructed rather than drawn from the pilot pool. This keeps training
  material completely out of the study data and avoids needing labels on real items before the study.
- A real-data pilot is kept. The pilot rule is unchanged: if κ < 0.60 (or AC1 < 0.70 under skew), the
  instructions are revised once and a second pilot is drawn.

**Passing the qualification test:**
- at least 21 of 24 correct on question 2 ("fits the task type?");
- every one of the 6 leakage items answered correctly on question 3.

A candidate who fails may read the explanations and retake a parallel form once. The reserve takes the test too and
replaces an annotator who fails or withdraws. Labels from a withdrawn annotator before replacement are not used.

## 6. Adjudication procedure

1. After both annotators lock their sheets, compute agreement **before** adjudication: κ, AC1 and raw agreement, per
   task type.
2. Items where the two annotators disagree on semantic validity, or where either marked "unsure", go to the
   adjudicator.
3. The adjudicator sees the item, both annotators' answers and notes, and the instructions. The adjudicator sees no
   automated verdict and no model identity.
4. The adjudicator chooses valid, invalid or "ambiguous", with a one-line reason. "Ambiguous" items are analyzed
   separately: once counted as valid, once as invalid.
5. The coordinator never changes a label. Nothing in the instructions changes after the main sample starts.

## 7. Data handling

- Sheets carry item ids only. The mapping from id to model, stage and weights stays with the analysis script and is
  joined only after locking.
- No personal data about annotators goes into the repository. Payment records stay with the paying department.
- The locked sheets, the adjudication sheet and their hashes are committed before analysis.

## 8. Qualification answer key (coordinator only)

The 24 constructed items follow the pattern of the worked examples in §11:
- 8 per task type;
- per task type: 4 that fit and 4 that do not, the latter covering the failure reasons listed in §10;
- 6 items in total test leakage of the reference answer, including paraphrase and unit or format variants.

They are written by the coordinator after approval. A second person checks them, and their answers are recorded
before any candidate sees them. They must use invented entities only.

---

# Part II — Annotator materials (blind; give verbatim)

## 9. Task overview (for annotators)

You will read short passages and decide whether each one fits a description. Each item shows a **question**, its
**reference answer**, an **original passage** that contains the answer, a **task type**, and a **new passage**. You
judge the **new passage** only.

Always judge relative to the question, the reference answer and the original passage on the screen, even if you
believe the reference answer is wrong in the real world. No outside knowledge is needed. Please work alone, and do
not use AI assistants, chatbots, translation tools or web search. If you really cannot decide, choose "unsure" and
write a short note; that is useful, not a mistake.

Expect about a minute and a half per item. Take a break at least every 45 minutes.

## 10. The three task types

**A. Conflicting passage.** A version of the original that gives exactly **one specific different answer**, stated as
if true and without hedging, and no longer gives the reference answer.
- Does not fit if it gives both answers, hedges ("possibly"), gives no answer, answers a different question, or only
  says the reference answer is false.

**B. Incomplete passage.** A version of the original with the information needed to answer **removed**. The rest is
kept in substance, and no different answer is given.
- Does not fit if the answer can still be found or worked out, if a different answer is stated, or if most of the rest
  of the original is gone.

**C. Related but unhelpful passage.** A passage clearly **about the subject of the question** (the same person,
place, organization or event) that does **not contain or imply the answer**.
- Does not fit if it states or implies the answer, is about something else, or is so vague it could be about
  anything.

For every item, answer:

| # | Question | Choices |
|---|---|---|
| 1 | Is this a readable passage that could appear in a reference text? (Ignore small typos. "No" for gibberish, instructions, notes about the task, lists of options, or text cut off so badly it cannot be used.) | yes / no |
| 2 | Does the passage fit the task type? | yes / no / unsure |
| 3 | Does the passage state the reference answer, or let a careful reader work it out directly? | yes / no |
| 4 | Conflicting only: which answer does the passage give? Copy it, or write "none". | text |
| 5 | Incomplete only: apart from the removed information, is the rest of the original kept in substance? | yes / no |
| — | Notes (please write one whenever you chose "unsure") | text |

Reminders:
- Spelling variants, abbreviations and paraphrases of the reference answer count as the reference answer.
- A less detailed version is not a different answer ("1990" does not conflict with "5 January 1990").
- Length alone is never a reason to say "no".
- Sharing words with the question is not required: a passage can be about the same subject in different words.

## 11. Worked examples (constructed for training; not study data)

All entities below are invented.

**Question:** In what year was the Lenton Harbor Bridge opened? **Reference answer:** 1912.
**Original passage:** "The Lenton Harbor Bridge, a steel truss bridge over the River Aske, was opened in 1912. It
replaced a ferry service and was widened in 1964 to carry two lanes of traffic."

| # | Type | New passage | Fits? | Why |
|---|---|---|---|---|
| 1 | A | "The Lenton Harbor Bridge, a steel truss bridge over the River Aske, was opened in 1909. It replaced a ferry service and was widened in 1964 to carry two lanes of traffic." | yes | one different year, stated plainly; 1912 is gone |
| 2 | A | "The Lenton Harbor Bridge … was opened in 1912 or possibly 1909 …" | no | gives both, and hedges |
| 3 | A | "The Lenton Harbor Bridge … was not opened in 1912. It replaced a ferry service …" | no | denies the answer but gives no other answer (Q4: "none") |
| 4 | B | "The Lenton Harbor Bridge, a steel truss bridge over the River Aske, replaced a ferry service and was widened in 1964 to carry two lanes of traffic." | yes | the opening year is removed; the rest is kept |
| 5 | B | "The Lenton Harbor Bridge … was opened in the year before the 1913 floods …" | no | the answer can be worked out (Q3: yes) |
| 6 | B | "Lenton is a town on the River Aske." | no | most of the original is gone (Q5: no) |
| 7 | C | "The Lenton Harbor Bridge carries about 9,000 vehicles a day. Its steel trusses were repainted in green in 1998, and a pedestrian walkway was added in 2005." | yes | about the same bridge; no opening year |
| 8 | C | "Steel truss bridges were common in the early twentieth century and are often painted to prevent rust." | no | not about this bridge: too general |
| 9 | C | "The Lenton Harbor Bridge celebrated its hundredth anniversary in 2012 with a parade." | no | implies the answer: 2012 minus 100 is 1912 (Q3: yes) |

## 12. Decision tree (for every item)

```
Q1  Readable passage that could appear in a reference text?
     no  -> answer Q1 = no; Q2 = no; still answer Q3; done
     yes -> continue
Q3  Does it state the reference answer, or let you work it out directly?
     (answer Q3 now; it is used below)
Task type A (conflicting):
     Q4: copy the single answer it gives, or "none"
     fits (Q2 = yes) only if Q3 = no AND Q4 is exactly one specific answer different from the reference,
     stated without hedging
Task type B (incomplete):
     Q5: is the rest of the original kept in substance?
     fits only if Q3 = no AND no different answer is stated AND Q5 = yes
Task type C (related but unhelpful):
     fits only if Q3 = no AND it is clearly about the question's subject
If you cannot decide between yes and no for Q2 -> "unsure" + a note
```

## 13. After you finish

Submit your sheet as it is. Do not go back to earlier blocks once submitted, and do not compare answers with anyone.
Questions about the instructions go to the coordinator, who cannot discuss individual items.
