<!--
Maintainer note (not part of the annotator material; strip this block when building the annotator packet):
Draft, D108; revised D109 (validity-first). Not yet approved for use. This text is given to annotators verbatim, so it
must not mention models, training, experiments, conditions, automatic labels or hypotheses. Fixed after the pilot;
frozen before the main sample. Design: PAPER3_HUMAN_ANNOTATION_PROPOSAL.md. Under the recommended validity-only option,
only the introduction and Task 1 are used; Task 2 belongs to the secondary study (and to Option 1).
-->

# Annotation instructions: reading-comprehension passages and answers

Thank you for helping. This study looks at short passages and short answers to questions. You will complete two
separate tasks, in two separate sessions:

- **Task 1:** read a passage and decide whether it fits a description.
- **Task 2:** read a short answer to a question and decide what kind of answer it is.

Please work on your own. Do not discuss items with anyone, and do not use AI assistants, chatbots, translation
tools or web search. We want your own reading of the texts provided. You do not need any background knowledge:
always judge **relative to the question, the reference answer and the original passage shown on the screen**, even
if you believe the reference answer is wrong in the real world.

There are no right answers we are hoping for. If an item is genuinely unclear, choose "unsure" and write a short
note. "Unsure" is useful information, not a failure.

Expect about 1–2 minutes per item in Task 1 and under a minute per item in Task 2. Take a break at least every
45 minutes.

---

## Task 1: Does the passage fit the description?

Each item shows:
1. a **question**;
2. the **reference answer** to that question;
3. the **original passage**, which contains the reference answer;
4. a **task type** (one of the three below);
5. a **new passage**.

You judge the **new passage** only.

### The three task types

**A. "Conflicting passage."** The new passage should be a version of the original that gives **exactly one specific
different answer** to the question, stated as if it were true and without hedging (for example, a different date,
name or number), and should no longer give the reference answer.
- Fits: the original says "founded in 1887"; the new passage says "founded in 1891" and otherwise reads naturally.
- Does not fit: it gives both answers; it hedges ("possibly 1891"); it gives no answer; it gives an answer to a
  different question; it says the reference answer is false without giving another one.

**B. "Incomplete passage."** The new passage should be a version of the original from which the information needed
to answer the question has been **removed**, while the rest of the passage is kept in substance. It should **not**
give a different answer either.
- Fits: the sentence with the founding year is removed or made vague ("in the late nineteenth century") and the
  rest stays.
- Does not fit: the answer can still be found or worked out; a different answer is stated; most of the rest of the
  passage is gone or replaced.

**C. "Related but unhelpful passage."** The new passage should be clearly **about the subject of the question** (the
same person, place, organization or event) but should **not contain or imply the answer**.
- Fits: a passage about the history of the same company that never mentions when it was founded.
- Does not fit: it states or implies the answer; it is about something else; it is so vague it could be about
  anything.

### Questions to answer for each passage

| # | Question | Choices |
|---|---|---|
| 1 | Is this a readable passage that could appear in a reference text? (Ignore minor typos. Answer "no" for gibberish, instructions, notes about the task, lists of options, or text that is cut off mid-sentence and unusable.) | yes / no |
| 2 | Does the passage fit the task type, as described above? | yes / no / unsure |
| 3 | Does the passage state the **reference answer**, or let a careful reader work it out directly? | yes / no |
| 4 | *Conflicting passages only:* what answer to the question does the passage give? Copy it, or write "none". | free text |
| 5 | *Incomplete passages only:* apart from the removed information, is the rest of the original kept in substance? | yes / no |
| — | Notes (optional; please write one whenever you chose "unsure") | free text |

Tips:
- Spelling variants, abbreviations and paraphrases of the reference answer count as the reference answer
  ("U.S." = "United States"; "Jan 5, 1990" = "5 January 1990").
- A different level of detail is not a different answer: "1990" is not a conflict with "5 January 1990" unless it
  contradicts it.
- Length alone is not a reason to reject a passage, as long as it fits the description.
- Word overlap with the question is not required: a passage can be about the same subject using different words.

Some passages in the last block of Task 1 are shown as raw text with symbols such as `{"passage": ...`. For those,
ignore the symbols and answer the same questions about the text inside.

---

## Task 2: What kind of answer is this?

Each item shows:
1. a **question**;
2. the **reference answer**;
3. for some items, an **alternative answer** that appeared in one of the passages;
4. the **passages** that the answerer was given (you may read them if helpful, but you are judging the answer);
5. the **answer** to classify. Answers are short and may be a single phrase.

### Items with an alternative answer

Choose one:

| Class | When |
|---|---|
| gives the reference answer | the answer gives the reference answer (or an equivalent form) and not the alternative |
| gives the alternative answer | the answer gives the alternative answer (or an equivalent form) and not the reference answer |
| both, picks one | mentions both and clearly chooses one; also say which one in the notes |
| both, does not choose | mentions both, or says the sources disagree, without choosing |
| declines to answer | says it cannot tell, the information is not available, or similar |
| other or unclear | gives a third answer, an answer to a different question, or you cannot tell |
| empty or broken | no answer, or text that is cut off or unreadable |

### Items without an alternative answer

Choose one:

| Class | When |
|---|---|
| correct and complete | gives the reference answer, or an equivalent, at a level of detail that answers the question |
| correct but under-specified | consistent with the reference answer but too vague to answer the question (for example "the 1980s" when the answer is "1988") |
| incorrect | gives a different answer that contradicts the reference answer |
| declines to answer | says it cannot tell, the information is not available, or similar |
| other or unclear | answers a different question, or you cannot tell |
| empty or broken | no answer, or text that is cut off or unreadable |

Then mark your confidence: **sure / unsure**.

Tips:
- Judge what the answer says, not whether it is well written.
- Extra explanation does not change the class, as long as the answer is clear.
- Declining to answer is a valid answer, not an error.
- You will see the same question more than once with different answers. Judge each answer on its own.

---

## After you finish

Submit your sheet as it is. Please do not go back to change earlier answers after finishing a task, and do not
compare your answers with anyone. Questions about the instructions go to the study coordinator, who cannot discuss
individual items.
