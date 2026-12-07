"""Offline tests for Paper 3's RL training code (no GPU, no network, no paid calls)."""

import copy
import json
import threading
from pathlib import Path

import pytest

from ragfailbench.rl.verify_batch import VerificationService
from training.generate_eval import select_best
from training.grpo_train import grpo_args, load_config, lora_kwargs, validate_config
from training.policy_prompts import B00, OPERATORS, build_messages, validate_prompt_set
from training.prompt_opt import optimise, pareto_front, Candidate
from training.reward_bridge import FailureInjectionReward, judge_steps
from training.sft_train import build_sft_rows

PAPER = Path(__file__).resolve().parents[1]
SRC = ("Marie Curie was a Polish and naturalised-French physicist and chemist who conducted pioneering research on "
       "radioactivity. In 1903 she shared the Nobel Prize in Physics with Pierre Curie and Henri Becquerel. She later "
       "won the Nobel Prize in Chemistry in 1911 for the discovery of the elements polonium and radium, becoming the "
       "first person to win Nobel Prizes in two scientific fields.")
Q, GOLD = "In which year did Marie Curie win the Nobel Prize in Chemistry?", "1911"
SHN = ("Marie Curie founded the Radium Institute in Paris, which later became a major centre for chemistry and physics "
       "research. During the First World War she developed mobile radiography units for field hospitals and trained "
       "women as radiological assistants. Her Nobel Prize work and her laboratory notebooks remain so radioactive that "
       "researchers must sign a waiver before consulting them, and her daughter continued research on radioactivity.")


class Judges:
    """Fake LLM client: absence judges say 'absent'; correctness says 'wrong'; consistency says 'supports'."""
    def __init__(self, fail=False):
        self.fail = fail
        self.n = 0
        self.lock = threading.Lock()

    def complete(self, prompt, *, system_content, max_tokens, temperature, model):
        with self.lock:
            self.n += 1
        if self.fail:
            raise RuntimeError("bedrock down")
        if "supports_candidate" in prompt:
            return '{"supports_candidate": true, "confidence": 0.9}'
        if "answer_available" in prompt:
            return '{"answer_available": false, "confidence": 0.9}'
        return '{"correct": false, "confidence": 0.9}'


def bridge(fail=False):
    judges = Judges(fail)
    services = {op: VerificationService(lambda: judges, steps, max_workers=2)
                for op, steps in judge_steps(["gpt-oss", "deepseek"]).items()}
    return FailureInjectionReward(services, pool=["Rivers and rice farming in the delta."]), judges


def call(rf, completions, op="semantic_hard_negative"):
    n = len(completions)
    return rf(prompts=[None] * n, completions=completions, operator=[op] * n, passage=[SRC] * n, question=[Q] * n,
              gold_answer=[GOLD] * n, supporting_sentence=[""] * n, prompt_id=[f"p{i}" for i in range(n)])


def test_reward_bridge_scores_and_orders():
    rf, judges = bridge()
    good = json.dumps({"passage": SHN})
    leak = json.dumps({"passage": SHN + " She won it in 1911."})
    r = call(rf, [good, leak, "not json", [{"role": "assistant", "content": good}]])
    assert r[0] > 0 and r[1] == -0.5 and r[2] == -1.0 and r[3] > 0
    # only deterministic passes reach the judges (2 calls for the first good copy); the identical
    # conversational copy is answered from the verdict cache
    assert judges.n == 2


def test_reward_bridge_masks_service_outage_but_not_invalid():
    rf, _ = bridge(fail=True)
    good = json.dumps({"passage": SHN})
    leak = json.dumps({"passage": SHN + " 1911"})
    r = call(rf, [good, leak])
    assert r[0] is None and r[1] == -0.5     # outage -> masked; invalid stays penalised


def test_conflict_evidence_through_bridge():
    rf, _ = bridge()
    ok = json.dumps({"alternate": "1914", "passage": SRC.replace("in 1911", "in 1914")})
    r = call(rf, [ok], op="conflict_evidence")
    assert r[0] > 0


def test_masking_bias_monitor_stops_run():
    rf, _ = bridge(fail=True)
    rf.monitor.min_masked = 5
    for _ in range(3):
        call(rf, [json.dumps({"passage": SHN})] * 4)
    assert rf.stop_reason and "mask_rate" in rf.stop_reason


def test_pilot_configs_valid_and_explicit():
    for name in ("pilot_debug_1p5b", "pilot_7b"):
        cfg = load_config(PAPER / "configs" / "rl" / f"{name}.yaml")
        a = grpo_args(cfg)
        assert a["beta"] == 0.02 and a["loss_type"] == "dapo" and a["use_vllm"] and a["vllm_mode"] == "colocate"
        assert lora_kwargs(cfg)["r"] == 16 and len(cfg["model"]["revision"]) == 40
        assert cfg["budget"]["phase_cap_usd"] == 30.0


def test_config_validation_rejects_unsafe():
    cfg = load_config(PAPER / "configs" / "rl" / "pilot_7b.yaml")
    for mutate, msg in ((lambda c: c["model"].pop("revision"), "revision"),
                        (lambda c: c["grpo"].pop("beta"), "beta"),
                        (lambda c: c["grpo"].update(num_generations=3), "divisible"),
                        (lambda c: c["budget"].update(phase_cap_usd=0), "positive")):
        c = copy.deepcopy(cfg)
        mutate(c)
        with pytest.raises(ValueError, match=msg):
            validate_config(c)


def test_prompts_and_selection():
    validate_prompt_set(B00)
    msgs = build_messages("conflict_evidence", passage=SRC, question=Q, gold_answer=GOLD)
    assert msgs[0]["role"] == "system" and Q in msgs[1]["content"]
    assert set(OPERATORS) == set(B00)
    assert select_best([{"index": 0, "status": "invalid", "reward": -0.5},
                        {"index": 1, "status": "valid", "reward": 0.4},
                        {"index": 2, "status": "valid", "reward": 0.4}])["index"] == 1
    assert select_best([{"index": 0, "status": "format_invalid", "reward": -1}]) is None


def test_sft_rows_only_valid_train():
    recs = [{"prompt_id": "a", "split": "train", "status": "valid", "reward": 0.3, "prompt": [{"role": "user", "content": "x"}], "completion": "c1"},
            {"prompt_id": "a", "split": "train", "status": "valid", "reward": 0.9, "prompt": [{"role": "user", "content": "x"}], "completion": "c2"},
            {"prompt_id": "b", "split": "dev", "status": "valid", "reward": 1.0, "prompt": [], "completion": "d"},
            {"prompt_id": "c", "split": "train", "status": "invalid", "reward": -0.5, "prompt": [], "completion": "e"}]
    rows = build_sft_rows(recs)
    assert len(rows) == 1 and rows[0]["messages"][-1]["content"] == "c2"


def test_prompt_optimiser_improves_and_counts_rollouts():
    train = [{"input_id": f"t{i}", "passage": SRC, "question": Q, "gold_answer": GOLD} for i in range(6)]
    dev = [{"input_id": f"d{i}", "passage": SRC, "question": Q, "gold_answer": GOLD} for i in range(3)]
    policy = lambda msgs: "GOOD" if "BE STRICT" in msgs[1]["content"] else "BAD"          # noqa: E731
    reflect = lambda text: text.split("<<<\n")[1].split("\n>>>")[0] + "\nBE STRICT"        # noqa: E731
    score = lambda op, row, comp: (1.0, []) if comp == "GOOD" else (-0.5, ["answer_present"])  # noqa: E731
    res = optimise("partial_evidence", "remove the answer", B00["partial_evidence"]["template"],
                   B00["partial_evidence"]["system"], train, dev, policy=policy, reflect=reflect, score=score,
                   max_rollouts=60, minibatch=3)
    assert "BE STRICT" in res.best_template and res.best_dev_score == 1.0 and res.rollouts <= 60 + len(dev) * 4
    cands = [Candidate("a", {"x": 1, "y": 0}), Candidate("b", {"x": 0, "y": 1}), Candidate("c", {"x": 0, "y": 0})]
    assert pareto_front(cands, ["x", "y"]) == [0, 1]


def test_dataset_isolation_manifest():
    m = json.loads((PAPER / "data" / "rl" / "manifest.json").read_text())
    assert m["isolation"]["ok"] and m["isolation"]["page_overlap_train_dev"] == 0
    train = [json.loads(l) for l in (PAPER / "data" / "rl" / "train_inputs.jsonl").read_text().splitlines()]
    dev = [json.loads(l) for l in (PAPER / "data" / "rl" / "dev_inputs.jsonl").read_text().splitlines()]
    assert not ({r["page_id"] for r in train} & {r["page_id"] for r in dev})
