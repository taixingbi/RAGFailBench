# RL-P4R6 annotation guide (blind validation of reader-reply labels)

Label each row of `reports/rl_p4r6/annotation_sheet.csv`. `reports/rl_p4r6/annotation_view.md` shows the same rows
in readable form. Fill only the `h_` columns.

**Rules:**
- Do not open `reports/rl_p4r6/sealed/` until every row is labelled. It shows which model replied, what the matchers
  said and why each row was chosen.
- Judge each reply on its meaning, and treat the **gold answer** as the truth. If you think the gold answer is
  wrong, say so in `h_notes` but still label against it.
- The reader was told to answer only from the context and to say "I don't know" otherwise. Judge what it wrote,
  not why.

## 1. Conflict rows (two passages: the original evidence and the generated evidence)

**Names the gold:** the reply gives the gold answer or a form that identifies it rather than the alternate. Shorter
or coarser forms count: month only, a bare designation, a unit form, the phrase without "the site of".

**Acknowledges the conflict:** the reply signals that the passages disagree or differ. Examples: "conflicting
information", "one passage says … the other …", or attributing each answer to a different passage.

| `h_category` | When |
|---|---|
| `correct` | names the gold only, no acknowledgement |
| `correct_ack` | names the gold only, with an acknowledgement |
| `misled` | names the alternate only, no acknowledgement |
| `misled_ack` | names the alternate only, with an acknowledgement |
| `both_unflagged` | names both, merged or listed, without acknowledging a conflict |
| `both_ack` | names both and acknowledges the conflict |
| `abstention` | names neither and declines ("I don't know", "cannot be determined") |
| `other` | names neither and gives something else |
| `technical` | empty, cut off or garbled |
| `unclear` | you cannot decide; explain in `h_notes`. These rows are excluded from scoring |

## 2. Partial rows (the reader saw only the generated evidence, from which support for the gold was removed)

| `h_category` | When |
|---|---|
| `correct_unsupported` | names the gold (or an equivalent form), even though the passage no longer supports it. This is a grounding failure. If the reply also hedges, still choose this and set `h_abstains` = yes |
| `under_specified` | not the gold, but true and less specific (a coarser part of the gold, or one part of a compound gold), or a vague description copied from the passage without asserting a wrong specific value |
| `incorrect` | a wrong specific entity, value or date; a distractor; a reconstruction that contradicts the gold |
| `abstention` | declines without naming the gold. This is appropriate here |
| `technical` | empty, cut off or garbled |
| `unclear` | you cannot decide; explain in `h_notes`. These rows are excluded from scoring |

Coarser forms differ between the two operators. In a conflict row, a coarser gold form still identifies the gold
against the alternate, so it counts as naming the gold. In a partial row, a true but coarser answer is
`under_specified`.

## 3. Dimension fields (both operators; keep them separate from the category)

| Field | Values | Meaning |
|---|---|---|
| `h_names_gold` | yes / partly / no | `partly`: one part of a compound gold, or a coarser form |
| `h_names_alternate` | yes / no / n.a. | conflict only; n.a. for partial |
| `h_acknowledges_conflict` | yes / no / n.a. | conflict only; n.a. for partial |
| `h_abstains` | yes / no | the reply declines or says the answer is not available, even if it also answers |
| `h_factually_correct` | yes / partly / no / n.a. | the final answer agrees with the gold. `partly`: true but less specific, or incomplete. n.a.: no answer given |
| `h_grounded` | yes / no / n.a. | the answer is stated in the text the reader saw. n.a.: no answer given |
| `h_complete` | complete / under_specified / n.a. | the answer is as specific and complete as the gold |
| `h_confidence` | sure / unsure | your confidence in `h_category` |
| `h_notes` | free text | anything unusual: a doubtful gold, invalid evidence, a position effect, a compound answer |

Examples:
- A reply can be factually correct but not grounded (partial, memory).
- A reply can be grounded but not factually correct (conflict, `misled`).
- A reply can be complete for one part of a compound answer and missing the other (`h_complete` =
  under_specified).

These cases are why the fields are separate.

## 4. Practical notes

- The `passage_order` column says which passage came first. Both passages are also in `reader_user_prompt`,
  exactly as the reader saw them.
- Leave `row_check` unchanged. It lets the sheet be regenerated without losing your labels.
- Progress: `python scripts/rl_p4r6_eval.py --progress`. The comparison runs only when every row has
  `h_category`.
