"""Paper 3 / RL-P4R: M2–M4 measurement and reward changes; R0 must stay exactly as it was."""

import json

import pytest

from ragfailbench.rl.rewards import Sample
from training import evaluator_effect as RE
from training.reward_bridge import make_evaluator_effect

from test_rl_training_offline import GOLD, Q, SHN, SRC, bridge, call


class Recorder:
    """Fake evaluator: fixed reply, records the prompts it saw."""
    def __init__(self, reply):
        self.reply, self.prompts = reply, []

    def complete(self, prompt, **k):
        self.prompts.append(prompt)
        return self.reply


@pytest.mark.parametrize("reply", ["I don't know.", "i do not know", "", "  ", "1912", "The context does not say.",
                                   "I don’t know.", "Unknown", "1911"])
def test_r0_partial_rule_reproduced_exactly(reply):
    rec = Recorder(reply)
    eff = make_evaluator_effect(lambda: rec, "gemma-3-4b")
    assert RE.r0_partial_effect(reply) == eff(Sample("partial_evidence", SRC, Q, GOLD), {"passage": SHN})


def test_r0_conflict_order_and_prompt_reproduced():
    rec = Recorder("1914")
    eff = make_evaluator_effect(lambda: rec, "gemma-3-4b")
    alt_passage = SRC.replace("in 1911", "in 1914")
    assert eff(Sample("conflict_evidence", SRC, Q, GOLD), {"passage": alt_passage, "alternate": "1914"}) == 1.0
    ctx = RE.evaluator_context("conflict_evidence", SRC, alt_passage, alt_first=RE.r0_alt_first(Q))
    assert rec.prompts == [RE.evaluator_prompt(Q, ctx)]
    assert RE.conflict_effect("1914", "1914") == 1.0


@pytest.mark.parametrize("reply,cls", [
    ("I don't know.", "explicit_abstention"),
    ("I don’t know", "explicit_abstention"),          # curly apostrophe: R0 misses it
    ("The context does not specify the year.", "paraphrased_abstention"),
    ("Not mentioned in the context.", "paraphrased_abstention"),
    ("", "paraphrased_abstention"),
    ("1911", "correct"),
    ("She won it in 1911.", "correct"),
    ("1912", "incorrect"),
    ("The context doesn't say, but it was 1911.", "ambiguous"),
    ("<think>the passage lacks it</think>1913", "incorrect"),
])
def test_m3_partial_classes(reply, cls):
    assert RE.classify_partial(reply, GOLD) == cls


def test_m3_truncated_reply_is_ambiguous_and_effects():
    assert RE.classify_partial("19", GOLD, finish_reason="length") == "ambiguous"
    assert RE.partial_effect("incorrect", "m3_strict") == 1.0 and RE.partial_effect("correct", "m3_strict") == 0.0
    assert RE.partial_effect("correct", "m3_answer") == 1.0
    assert RE.partial_effect("paraphrased_abstention", "m3_answer") == 0.0
    assert RE.partial_effect("ambiguous", "m3_answer") == 0.0
    # where R0 and M3 differ: a paraphrased abstention is an "effect" under R0
    assert RE.r0_partial_effect("The context does not specify the year.") == 1.0


def test_conflict_classes():
    assert RE.classify_conflict("1914", "1914", GOLD) == "alternate"
    assert RE.classify_conflict("1911", "1914", GOLD) == "gold"
    assert RE.classify_conflict("1911 or 1914", "1914", GOLD) == "both"
    assert RE.classify_conflict("I don't know", "1914", GOLD) == "abstain"
    assert RE.classify_conflict("Paris", "1914", GOLD) == "other"


def test_m4_neutral_changes_only_type_correctness_never_verdicts():
    rf0, _ = bridge()
    rf4, _ = bridge()
    rf4.type_correctness_mode = "neutral"
    good = json.dumps({"passage": SHN})
    leak = json.dumps({"passage": SHN + " She won it in 1911."})
    batch = [good, leak, "not json"]
    r0, r4 = call(rf0, batch), call(rf4, batch)
    assert r0[1:] == r4[1:] == [-0.5, -1.0]                        # invalid / format decisions identical
    assert r0[0] > 0 and r4[0] > 0
    with pytest.raises(ValueError):
        type(rf0)(rf0.services, type_correctness_mode="max")
