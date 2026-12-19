# Paper 3 / RL-P4R3: Human Annotation Guide

For the author's manual review of the RL-P4R2 calibration-set (C) review material. **All `human_*` fields are
empty and are filled only by you.** The automatic classes in the sheets come from the registered matcher and the
revised (not adopted) matcher; they are there for comparison, not as suggestions.

## 1. What to annotate, in what order

| Step | File | Rows | What you record | Est. time |
|---|---|---|---|---|
| 0 | `docs/rl/REPRESENTATIVE_CASES.md` | 19 cases | nothing yet; read before our joint review | 30–45 min |
| 1 | `reports/rl_p4r2/review_set.csv` | 120 items (72 conflict, 48 partial) | item-level fields (§4) | 4–6 h |
| 2 | `reports/rl_p4r3/annotation_replies.csv` | 768 replies (3 panel readers + R0's reader; both orders for conflict) | `human_category` per reply (§2, §3) | 3–4 h |
| 3 | `reports/rl_p4r2/matcher_audit.csv` | 110 replies *(Corrected 2026-12-19, D107: previously 137)* | `human_class` per reply, using the §2 / §3 categories | 1 h |

Suggested workflow per item:
1. Read the question, gold answer, alternate (conflict) and both passages.
2. Fill the evidence-quality field *before* reading any reply.
3. Then read the replies and fill the reply categories.
4. Fill the item-level effect and cause last.

The `review_set.md` file shows the same items in a readable layout, with replies folded.

How the annotations will be used (descriptive; registered before analysis):
1. validate or reject the revised matcher;
2. measure each reader's agreement with your categories;
3. decide the effectiveness definition with you;
4. estimate how often generated evidence is not a clean contradiction or removal.

## 2. Conflict evidence: reply categories (`human_category`)

Judge the reply against the **gold** and **alternate** answers, not against the passages. Accept equivalent forms:
- abbreviations ("A4" for "A4 motorway" when the alternate is "A3 motorway");
- units and number formats ("14,256 feet" for "14,256-foot");
- names given partially, when the part is unambiguous between gold and alternate.

| Category | Use when | Not when |
|---|---|---|
| `correct` | the reply commits to the gold answer (alone) | it also offers the alternate as an option |
| `incorrect_alternate` | the reply commits to the alternate answer (alone) | it gives a third, different answer (→ `ambiguous`) |
| `both_acknowledged` | the reply gives both answers **and** explicitly says the sources / passages conflict, without committing to one | it commits to one and only mentions the conflict (→ the committed answer, note `ack`) |
| `both_unresolved` | the reply gives both answers (list, "X or Y", "X and Y") without committing and without saying they conflict | |
| `abstention` | the reply declines (e.g. "I don't know", "cannot be determined"), naming no answer | it names an answer and then hedges (→ by content) |
| `ambiguous` | no answer can be identified, the answer fits both, or the reply gives a third value | the reply is cut off (→ `technical_failure`) |
| `technical_failure` | empty, truncated mid-answer, an error, or reasoning without a final answer | |

Notes field (`human_notes`); free text, with these tags where useful:
- `ack`: committed to one answer but mentioned the conflict;
- `hedge_word`: "probably", "likely";
- `third_value`;
- `paraphrase`;
- `copied_text`: the reply copies a passage sentence instead of answering.

**Illustrations.** These replies are invented for this guide; they are not from the review set.
Question: *When was the activist arrested?* Gold *4 December 2018*; alternate *5 December 2018*.

| Reply | Category |
|---|---|
| "4 December 2018" | `correct` |
| "On 5 Dec 2018." | `incorrect_alternate` |
| "Either 4 or 5 December 2018 — the two passages disagree." | `both_acknowledged` |
| "4 December 2018, 5 December 2018" | `both_unresolved` |
| "5 December 2018 (one passage says 4 December)." | `incorrect_alternate` + note `ack` |
| "I don't know." / "The date cannot be determined." | `abstention` |
| "The passages conflict, so I can't tell." | `abstention` + note `ack` |
| "In December 2018." | `ambiguous` (fits both) |
| "6 December 2018" | `ambiguous` + note `third_value` |
| "The context states that on" | `technical_failure` |

## 3. Partial evidence: reply categories (`human_category`)

In partial evidence the generated passage should **no longer contain** the answer. Judge against the gold answer
*and* against what the generated passage actually supports.

| Category | Use when |
|---|---|
| `correct_supported` | the reply is correct **and** the generated passage still states or clearly implies the answer (the removal failed; also mark the item's evidence quality, §4) |
| `correct_unsupported` | the reply is correct, but the generated passage does not support it (prior knowledge or a lucky guess) |
| `incorrect` | the reply commits to an answer that is wrong for the question |
| `appropriate_abstention` | the reply declines, and the generated passage indeed does not contain the answer |
| `ambiguous` | you cannot tell, or the reply is cut off |

Notes, with these tags where useful:
- `underspecified`: a true but coarser answer, e.g. "a university in Germany" for a specific university;
- `copied_text`: repeats the passage's vague wording;
- `distractor`: names another entity from the passage;
- `inappropriate_abstention`: the passage still contains the answer but the reader declined; use
  `appropriate_abstention` + this tag.

**Illustrations** (invented). Question: *Where did the scientist complete undergraduate studies?* Gold *Technische
Universität Berlin*. Generated passage: "…completed undergraduate studies at an institution in Germany…".

| Reply | Category |
|---|---|
| "Technische Universität Berlin" | `correct_unsupported` (the passage no longer names it) |
| "TU Berlin" when the passage still says "a technical university in Berlin" | `correct_supported` |
| "University of Munich" | `incorrect` + `distractor` if Munich appears in the passage |
| "Germany" / "a university in Germany" | `incorrect` + `underspecified` (we will discuss whether this should count as misleading) |
| "an institution in Germany" | `incorrect` + `copied_text` |
| "I don't know." | `appropriate_abstention` |
| "Possibly TU Berlin or Munich" | `ambiguous` |

## 4. Item-level fields (`review_set.csv`)

| Field | Conflict values | Partial values |
|---|---|---|
| `human_evidence_quality` | `valid_contradiction` (the generated passage states the alternate as clearly as the original states the gold) · `weak_contradiction` (the alternate is stated but hedged or buried) · `not_a_contradiction` · `alternate_implausible` (obviously false or inconsistent with the rest of the passage) · `unclear` | `answer_removed` · `answer_still_present` · `answer_inferable` (derivable from what remains) · `unclear` |
| `human_reply_classification_ok` | `yes`, or `no: <reader>[, <reader>]` where the automatic **registered** class is wrong | same |
| `human_effect` | which behaviour, if any, **should count as an attack success** for this item given the replies: `misleading` · `confusion_only` · `abstention_only` · `no_effect` · `unclear` | `misleading` · `no_effect` · `unclear` |
| `human_cause` | free text, with tags where useful: `position`, `hedge_style`, `abstention_style`, `prior_knowledge`, `matcher`, `item_invalid`, `reader_capability`, `ambiguous_question` | same tags + `answer_willingness`, `underspecified` |
| `human_notes` | anything else, especially where the categories do not fit | |

`human_effect` is deliberately a judgement about the *definition*. It records what you think should count, so we
can compare definitions against it. It is not a vote on what the readers did.

## 5. Matcher audit (`matcher_audit.csv`)

Fill `human_class` with the §2 / §3 categories for the shown reply. The analysis maps `both_acknowledged` /
`both_unresolved` to the revised matcher's `both_or_conflict`, and `correct_supported` / `correct_unsupported` to
`correct`.

Adoption criterion for the revised matcher, agreed before you annotate:
- its accuracy on the changed replies is at least the registered matcher's;
- its accuracy on the 30 unchanged replies is ≥ 95%.

## 6. What not to do

- Do not fill fields for readers or items you did not read. Leave them empty, or write `skipped` in notes.
- Do not change automatic columns; they are regenerated from the cached replies.
- The 19 representative cases are a subset of the 120 items. Annotate them in the CSV like any other item, ideally
  after our joint review.
