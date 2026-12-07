# Paper 3 / RL-P3a stage 2, as run on the instance (2026-12-07, K = 150). Stage 1 / 1b drivers were
# not kept as files; their exact commands are in the `set -x` traces data/rl_p3a/run/logs/stage1*.log.
# usage on instance: bash /opt/rfb/stage2.sh <K = selected checkpoint step>
set -x
K=$1
cd /opt/rfb/papers/p3-adaptive-failure-synthesis
PY=../../.venv-rl/bin/python; M=Qwen/Qwen2.5-7B-Instruct; R=a09a35458c702b33eeacc393d103063234e8bc28
C=configs/rl/rl_p3a_7b.yaml; A=runs/rl_p3a_grpo_7b/checkpoint-$K; PS=runs/rl_p3a_b01/b01_prompt_set.json
CK=data/rl/dev_select_ckpt_subset.jsonl; EV=data/rl/dev_eval_prompts_B00.jsonl
mark() { echo "$(date -u +%H:%M:%S) $*" >> /opt/rfb/phases.log; }
mkdir -p runs/select runs/final
gen() { $PY -m training.generate_eval --model $M --revision $R "$@" > /opt/rfb/gen_$(basename ${@: -1} .jsonl).log 2>&1; mark gen_$(basename ${@: -1}) rc=$?; }
score() { d=runs/sc_$1; mkdir -p $d; ln -sf /opt/rfb/ledger.jsonl $d/cost_ledger.jsonl
  $PY -m training.score_samples --config $C --prompts $2 --samples $3 --out $d/$1_scored.jsonl > /opt/rfb/score_$1.log 2>&1; mark scored_$1 rc=$?; }
mark STAGE2_start_K$K
gen --prompts $CK --n 2 --adapter $A --prompt-set $PS --out runs/select/B05_sel.jsonl
gen --prompts $EV --n 4 --out runs/final/B00.jsonl
gen --prompts $EV --n 8 --prompt-set $PS --out runs/final/B01.jsonl
gen --prompts $EV --n 4 --adapter $A --out runs/final/B04.jsonl
gen --prompts $EV --n 4 --adapter $A --prompt-set $PS --out runs/final/B05.jsonl
score B05_sel $CK runs/select/B05_sel.jsonl &
score B00 $EV runs/final/B00.jsonl &
score B01 $EV runs/final/B01.jsonl &
score B04 $EV runs/final/B04.jsonl &
score B05 $EV runs/final/B05.jsonl &
wait
aws s3 sync runs/ s3://$RFB_BUCKET/$RFB_PREFIX/runs/rl_p3a/stage2/ --only-show-errors --exclude "*rl_p3a_grpo_7b*" --exclude "*optimizer.pt" && mark STAGE2_SYNCED
mark STAGE2_DONE
