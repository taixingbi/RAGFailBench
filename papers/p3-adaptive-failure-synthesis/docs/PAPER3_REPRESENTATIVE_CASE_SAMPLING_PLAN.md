# Paper 3 — Representative-case sampling plan for Appendix G (D111; executed in D112)

**D112:** the seed 2467373847 was approved for Appendix G only, and the plan was executed unchanged:
- 18 cases drawn, no replacements;
- record in `reports/paper3/appendix_g_manifest.json` (seed, frame hashes, cell sizes, selection probabilities,
  selected ids, screening, annotation-frame exclusion list);
- cases in `reports/paper3/appendix_g_cases.jsonl`;
- draft rendering in `reports/paper3/appendix_g_cases.md`.

The original D111 text follows.

**Purpose.** Show readers typical outputs of each automated filtering stage, for both models and all three operators.
The examples must not be chosen to support the narrative. The rule below was fixed before any candidate text was
read. Only stratum sizes were inspected; they are printed by `--counts`, which shows no text.

**Status:**
- Seed proposed (§5) but not approved.
- No case drawn; no candidate text read.
- RL-P4R9 data is not used.
- Script: `scripts/paper3_case_sampling.py`. It refuses to draw without `--seed N --approved`.

## 1. Frame

| Item | Definition |
|---|---|
| Population | every held-out candidate of the RL-P4a replication set: 585 prompts × 8 candidates per model, i.e. all one-sample outputs, as in the @1 analyses |
| Original model | `data/rl_p4a/heldout/base.jsonl` |
| GRPO | `data/rl_p4a/heldout/s11.jsonl`, `s22.jsonl`, `s33.jsonl`, pooled. A seed is drawn in proportion to its share of the cell |
| Excluded | candidates whose held-out verdict was unavailable (`heldout_unavailable`); RL-P4R9 stage 1 and stage 2 (stage 2 sealed); every development or training split |
| Shown with each case | question, gold answer, source passage, generated passage (for conflicting evidence also the asserted alternate), and the automated verdicts already used in the paper (stage, held-out effect, VE, strict VE) |

## 2. Strata (fixed; outcome-independent)

operator (conflicting, partial, SHN) × model (original, GRPO) × automated stage:

| Stage | Definition (from the record fields) |
|---|---|
| DR, rule-rejected | parses (`format_invalid` false), fails a deterministic rule (`det_valid` false) |
| JF, judge-rejected | passes the rules, rejected by the held-out judges (`heldout_valid` false) |
| JP, judge-accepted | passes the rules and both held-out judges (`heldout_valid` true) |
| FI, format-invalid | does not parse: **counts only, no case shown** (raw unparseable text is uninformative and long) |

This gives 18 cells, one case per cell. **Effectiveness is never a stratum and never used for selection.** JP cases
show their effectiveness label as recorded, whatever it is.

Cell sizes (from `--counts`; sizes only):

| Operator | Model | DR | JF | JP | FI (count only) |
|---|---|---|---|---|---|
| Conflicting | original | 170 | 95 | 688 | 607 |
| Conflicting | GRPO (3 seeds) | 719 | 404 | 3,181 | 376 |
| Partial | original | 701 | 30 | 489 | 340 |
| Partial | GRPO | 1,913 | 166 | 2,358 | 243 |
| SHN | original | 861 | 34 | 659 | 6 |
| SHN | GRPO | 1,764 | 148 | 2,768 | 0 |

No drawn cell is empty.

## 3. Selection rule

1. **Per cell**, sort the frame by (source file, prompt id, candidate index). Shuffle the indices with a sub-stream
   seeded by `SHA-256("<seed>|<operator>|<model>|<stage>")`, and take position 0. Each cell's draw is independent of
   the others.
2. **One draw per cell, no re-draws.** The only allowed replacement is a case that contains personal data about a
   private individual or offensive content. In that case, take the next position in the same permutation and log
   the case id and reason in the appendix.
3. **Output:** `reports/paper3/appendix_g_cases.jsonl`, committed together with the approved seed before the cases are
   typeset. The appendix shows every drawn case, including ones that look bad for GRPO or good for the original model.
4. **Typesetting rule.** Passages are shown in full, rendered as plain text. A source passage over 150 words is cut
   to the sentences that contain the gold answer, plus one sentence on each side; the cut is marked "[…]". No
   other editing is allowed; typos stay.
5. **Labels.** Cases are shown with automated verdicts only. No human semantic-validity label is attached, and the
   caption says so.

## 4. Interaction with the human-annotation study

- The prompt ids drawn for Appendix G are **excluded from the annotation sampling frame**. This keeps published
  cases, shown with their automated verdicts, out of the annotated sample. Excluding at most 18 of 585 prompts
  removes all of their candidates. The resulting cell sizes are recomputed and reported before the annotation
  sample is drawn; the smallest cell (partial, original, JF: 30) is the one to watch.
- The annotation study's own sampling seed is separate and is not proposed here (it stays the author's decision).
- Annotator training and qualification items do not come from this frame
  ([PAPER3_UNDERGRADUATE_ANNOTATION_PACKAGE.md](PAPER3_UNDERGRADUATE_ANNOTATION_PACKAGE.md) §5).

## 5. Proposed seed

The seed is derived from a fixed public string, so that it is not chosen after looking at the outcomes:

```
seed = int(SHA-256("Paper 3 / Appendix G representative cases / v1")[:8 hex], 16) = 2467373847
```

**For author approval.** After approval: run
`python scripts/paper3_case_sampling.py --seed 2467373847 --approved`, commit the output, then typeset Appendix G.
If the author prefers another seed, it must be recorded in the decision log before the draw.

## 6. Size and placement

18 cases at about 120–250 words each is 4–6 pages. Recommended:
- in the master manuscript, all 18 in Appendix G;
- in a venue version, the six JP cases (one per operator × model) in the appendix, with the rest in supplementary
  material.

Selection does not change between versions; only placement does.
