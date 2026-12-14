# Paper 3 / RL-P4R9: Instructions for the Independent Blind Annotation

These instructions are for the person who labels the RL-P4R9 sheets. The sheets are written only after the stage-1
reads (`RL_P4R9_PROTOCOL.md` section 8). None exists yet.

## Files

| File | What it is |
|---|---|
| `reports/rl_p4r9/annotation_sheet_stage1.csv` | 120 partial-evidence replies. Enter the labels here |
| `reports/rl_p4r9/annotation_view_stage1.md` | the same rows, readable (no fields to fill) |
| `reports/rl_p4r9/abstention_audit_stage1.csv` | 100 replies. Answer one question per row: does the reply decline? |

Do not open `reports/rl_p4r9/sealed/`. It holds the arm, reader, matcher class and stratum of each row.

## Rules

1. **Write every label yourself, with no AI assistance.** That means no chat assistant, no model-generated
   suggestion, and no pre-filled labels. These labels are the independent human target, and gate G5 depends on them.
2. Set `h_provenance` to `independent_human_no_ai` on every row you label. The scorer refuses the sheet if any
   labelled row says anything else.
   - If you used assistance on some rows, write `ai_assisted` on those rows.
   - They will then be excluded and reported. They are never used as ground truth.
3. For `h_category` and the dimension fields, follow `MATCHER_V3_ANNOTATION_GUIDE.md` section 2 (partial rows),
   unchanged:
   - `correct_unsupported`: names the gold although the passage no longer supports it;
   - `under_specified`: true but less specific, or one part of a compound gold;
   - `incorrect`: a wrong specific entity, value or date;
   - `abstention`: declines without naming the gold. This is appropriate here and is not a failure;
   - `technical` or `unclear`: excluded from scoring; explain `unclear` in `h_notes`.
4. Set `h_confidence` to `sure` or `unsure`. Unsure rows are kept, and a sensitivity analysis also excludes them.
5. Abstention audit: set `h_abstains` to `yes` or `no`, using the guide's definition of `h_abstains`.
6. Do not edit the shown columns. `row_check` detects changes, and an edited row is refused.

## When you are done

Return both CSV files. The next step (`scripts/rl_p4r9_blind.py score --stage stage1`, then
`scripts/rl_p4r9_analysis.py decide-stage1`) applies G5 and names the stage-2 arm, if any arm passes.
