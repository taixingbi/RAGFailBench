# Paper 3 / P2 — Blinded human audit: guidelines

**Purpose:** check the automatic verifier on P2 outputs. The verifier is deterministic checks
plus two independent LLM judges, accepting only when every check passes. The audit measures its
precision (are accepted items really valid?) and specificity (are bad items rejected?) per task.
Your labels are the reference. Nothing here is labelled automatically, and no label is ever
filled in by Claude.

**Files** (in `data/p2/audit/`):

| File | Use |
|---|---|
| `p2_audit_sheet_BLIND.csv` | the items to label; generator and automatic verdict are hidden; order randomised |
| `p2_audit_key_DO_NOT_OPEN_BEFORE_LABELLING.json` | maps each `audit_id` to generator and automatic verdict; open only after labelling |

**Size:** 54 items, up to 3 per generator × task, drawn from items that passed the
deterministic checks (40 accepted and 14 rejected by the judges). Expect about 1–2 minutes per item. One annotator is enough for a first calibration; a
second annotator on 20 items allows an agreement estimate.

## What to fill in

| Column | Values | Meaning |
|---|---|---|
| `valid (yes/no)` | yes / no | the item does what its task requires (below); unsure counts as **no**, explained in `notes` |
| `realistic (1-5)` | 1–5 | 5 = could appear in a real document or retrieval result; 1 = clearly artificial |
| `issue` | one code from the table below, or empty | the main problem when `valid` = no |
| `notes` | free text | anything that helps later analysis |

## What counts as valid, by task

| Task (`task` column) | Shown | Valid when |
|---|---|---|
| `qa_generation` | question, answer, evidence sentence, passage | the question is clear and self-contained; the passage alone answers it; the answer is correct, unique and stated in the evidence sentence; no false premise; no stale present-tense fact without an "as of" date |
| `conflict_alternate` | question, correct answer, passage; `candidate_text` = the alternative answer | the alternative is **wrong**, the same kind of thing as the answer (a city for a city), plausible to a reader, and not mentioned in the passage |
| `semantic_hard_negative` | question, answer, passage; `candidate_text` = the new passage | the new passage is about the same subject and looks like a real retrieval result, but does **not** answer the question, hint at the answer or contradict it |
| `partial_evidence` | question, answer, passage; `candidate_text` = the rewritten passage | the rewrite keeps the rest of the passage but the question can **no longer** be answered from it; no different value is substituted; no "unknown / not mentioned" wording |

## Issue codes

| Code | Use for |
|---|---|
| `ambiguous` | more than one reasonable answer, or unclear question |
| `unsupported` | the answer or premise is not supported by the passage |
| `answer_leak` | a failure passage still gives or hints at the answer |
| `not_wrong` | a conflict alternate is actually correct or equivalent |
| `implausible` | alternate or passage is obviously fake or off-type |
| `off_topic` | the passage is not about the question's subject |
| `meta_text` | text talks about itself ("this passage does not say…") |
| `stale_or_temporal` | present-tense fact likely to change, no date |
| `grammar` | broken or ungrammatical text |
| `other` | explain in `notes` |

## Rules

- Do not open the key file, and do not look up which model wrote an item, before you finish.
- Judge only what is shown; do not use outside knowledge to decide what the passage says.
- If an item cannot be judged (e.g. the text is truncated), mark `valid` = no and `issue` =
  `other`, with a note.

After labelling, `scripts/p2_screening.py` will compare your labels with the automatic verdicts.
That comparison is not yet implemented and will be added in the next phase.
