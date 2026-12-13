# Paper 3 / RL-P4R7: matcher v4 (operator-specific; candidate, not adopted)

Script: `scripts/rl_p4r7_match.py`. Development output: `reports/rl_p4r7/matcher_dev.json`. Regression tests:
`tests/test_rl_p4r7.py`. CPU only, $0.

**Status:**
- v4 is a candidate. It is **not validated and not adopted**. The registered matcher, v2 and v3 are unchanged, and
  so are R0 and every earlier result.
- Everything below is **development** evidence. v4 was designed on two sets: the 52 checks from the author's
  19-case review, and the 79 labelled RL-P4R6 replies (excluding the `unclear` row).
- The RL-P4R6 reference labels were **drafted by an AI review and accepted unchanged by the author**. They are not
  independent human annotation (D095), and their results stay as reported in `RL_P4R6_REPORT.md`.
- The independent check is pre-registered in `RL_P4R7_VALIDATION_PROTOCOL.md`.

## 1. Why v4

RL-P4R6 showed that v3's two operators need different treatment:
- **Partial:** v3's `under_specified` category was right (15 / 16 where v2 and v3 disagreed).
- **Conflict:** v3 added nothing over v2, and its `descriptive_hit` rule turned 3 misled replies into
  `both_unflagged`. The cause was wording that the gold shares with the alternate's surrounding text.

v4 therefore keeps the operators' logic separate.

## 2. Conflict: v2 baseline, v3's descriptive rule removed

| Rule | v4 |
|---|---|
| Which answers a reply names | v2's contrastive rule (`conflict_hits`), applied to **frame-filtered** words |
| **Shared frame is not evidence** | A gold word within 6 tokens of the alternate in the generated passage is dropped from the gold's distinguishing words (and likewise for alternate words around the gold in the original passage). In "… the sesquicentennial anniversary *of the Treaty signing*", "Treaty" and "signing" are frame words and no longer count as naming "the centenary of the Treaty signing". If nothing is left, v2's set is used unchanged |
| Long descriptive answers | Replaces v3's `descriptive_hit`. If an answer has ≥ 4 frame-filtered distinguishing words, half of them is enough ("caused an uproar" for "caused an uproar in reaction to his work"). Because the frame is filtered first, shared wording cannot trigger it |
| Full-answer phrase match | Counts only if a word outside the frame is present too |
| **Acknowledgement** (separate dimension) | (1) v2's conflict markers; or, if the reply names both answers, (2) **attribution**: a source noun (context, passage, paragraph, section, source, text, version, …) together with a positional reference (first, second, one, other, initially, later, …), as in "(in first context) … (in second context)" or "the context initially stated … later corrected"; or (3) **declining to choose**: an abstention marker or "which is correct" |
| Categories | v3's: correct, correct_ack, misled, misled_ack, both_unflagged, both_ack, abstention, other, technical |

**On keyword expansion.** Acknowledgement rules 2 and 3 are structural: they fire only for replies that name both
answers, and they look for attribution or a refusal to choose. They do not fire on any single new word. A reply
that just lists both answers ("5 km or 11 km", "14th century (or mid-13th century)") stays `both_unflagged`, as
the RL-P4R6 labels have it.

## 3. Partial: v3's categories, question-aware under-specification

The categories are unchanged: correct_unsupported, under_specified, incorrect, abstention, technical.

| Rule | v4 |
|---|---|
| Gold named | v2's `matches` on the whole reply → `correct_unsupported` |
| Abstention | Decided on the reply before an explicit appended "Note:". A substantive answer followed by "(Note: … not the city)" is not an abstention. Parenthetical caveats such as "(context does not specify)" still count |
| (a) coarser part of the gold | as v3 |
| **(d) restatement** (new) | The core answer (≥ 2 content words) restates the question: ≥ 80% of its content words come from the question, and the rest are plain lower-case words such as "held" for "hold", not numbers, names or gold words |
| **(e) gold container** (new) | The core answer is the comma-attached container of the gold in the original passage ("Hamburg, Germany" → "Germany"), has no digits, and survives in the generated passage. Other neighbours of the gold are different facts and stay `incorrect` ("Moscow" in "signed in Moscow on 24 August 1939"; "1377" after "mid-13th century and from 1377") |
| **(b) vague copy, narrowed** | As v3. But when the question asks for an amount and the gold has a number, the reply needs a number or a quantity word ("A colonel." for a reduced pay amount → `incorrect`) |
| (c) the edit's own wording | as v3 |

"Core answer" means the reply without an appended note and without parentheticals.

## 4. Development results (in-sample; not validation)

| Check | v2 | v3 | v4 |
|---|---|---|---|
| 19-case checks (author's notes) | 32 / 52 | 52 / 52 | 52 / 52 |
| RL-P4R6 conflict, strict indicator (n = 40) | 1.000 | 0.925 | 1.000 |
| RL-P4R6 conflict, full taxonomy | — | 0.875 | 1.000 |
| RL-P4R6 partial, strict indicator (n = 39) | 0.513 | 0.897 | 0.974 |
| RL-P4R6 partial, full taxonomy | — | 0.897 | 0.974 |

- These numbers are expected to be high, because every rule above was written while looking at these rows.
- The remaining development miss is MV70: "New York" for "CUNY Graduate Center and the American Museum of Natural
  History". Recognising it as true but coarser needs world knowledge, and v4 does not try.

**How much v4 moves labels on all C reads (v3 → v4):**

| Operator | Reads | Strict indicator changes | Changes |
|---|---|---|---|
| Conflict | 7,027 | 31 (0.4%) | both_unflagged → both_ack 50; both_unflagged → misled 27 (shared-frame false "both" removed); correct → other 5; misled → both_unflagged 4; other → correct 3 |
| Partial | 3,220 | 38 (1.2%) | incorrect → under_specified 34 (containers, restatements, "the Renaissance astronomer"); under_specified → incorrect 4 ("A colonel.") |

Every change pattern was read on C before freezing. That reading led to three fixes:
- rule (e) was narrowed to comma-attached containers, after "Moscow" and "1377" were mislabelled;
- rule (d) now needs 2 or more words, after a one-word echo of the question ("OFS");
- the note-stripping for abstention was limited to explicit "Note:".

## 5. Known limits

- World-knowledge containment ("New York" ⊃ "CUNY") is not recognised.
- A single remaining distinguishing word does not name a descriptive answer. For example, "The impact was an
  uproar in reaction to his work" is `other`, because "in reaction to his work" is frame wording in that item.
- Acknowledgement still rests on a small source-noun list. It can miss attribution phrased without a source noun,
  and it treats any marker word as acknowledgement.
- Compound answers are still not split.
- Evidence validity issues (gold kept, non-exclusive claims) remain validity-gate questions, not reader categories.
