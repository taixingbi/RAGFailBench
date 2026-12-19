# Paper 3 / RL-P4R5: matcher audit (v3 candidate; not adopted)

Script: `scripts/rl_p4r5_match.py` → `reports/rl_p4r5/matcher_audit.json`. That file contains the registered, v2 and
v3 class of every reply of the 19 cases, for 7 evaluators.

## 1. Development checks (in-sample)

These 52 checks are the author's case notes turned into expected categories (`RL_P4R5_PROTOCOL.md` §4). They come
from C, and the matcher was developed on them, so they show that the rules do what the notes ask. They do **not**
measure accuracy on new data.

| Matcher | Checks passed |
|---|---|
| Registered (R0's matcher) | 13 / 52 |
| v2 (RL-P4R2; its partial classes have no under-specified category) | 32 / 52 |
| **v3** | **52 / 52** |

**One development change after the first run:** v3 first passed 47 of 52 checks. All five failures were in Case 12,
where v2's contrastive-word rule needs more than half of the distinguishing words, and "caused an uproar" has 2 of
4. I added one rule (`descriptive_hit`): for answers of 3 or more content words, two adjacent distinguishing words
appearing adjacently in the reply count as naming that answer. This was made before the ablation ran, and it is
recorded here as a deviation from the pre-registered v3 definition.

## 2. How much v3 changes the strict indicator (all 7 evaluators, all orders)

| Set | Operator | Reads | Strict indicator changes | Registered 0 → v3 1 | Registered 1 → v3 0 |
|---|---|---|---|---|---|
| C | conflict | 7,098 | 2.9% | 132 | 73 |
| C | partial | 3,227 | **11.0%** | 13 | **341** |
| V | conflict | 6,608 | 2.1% | 79 | 57 |
| V | partial | 3,157 | 6.6% | 11 | 197 |

- **Conflict changes go both ways.** Short or bare forms now count, so some replies become `misled` (e.g. gemma4b
  "A3"). Merged answers no longer count as `misled`.
- **Partial changes are mostly 1 → 0:** under-specified answers no longer count as misleading.

**v3 category shares on C:**
- **Conflict:** correct 50.3%, misled 27.2%, both unflagged 14.1%, abstention 4.3%, both acknowledged 2.3%,
  technical 1.0%, other 0.7%.
- **Partial:** abstention 64.7%, incorrect 20.4%, under-specified 10.8%, correct unsupported 4.0%.

## 3. Status

v3 is **not validated and not adopted.** Validating it needs labels it was not built from. Two options:
- the author labels a sample of v3's decisions on V or new reads;
- a blind sample from the confirmation set, once that set is read.

Until then, every RL-P4R5 result that uses v3 is also reported against the registered measure (the "secondary
target").
