# Paper 3 / RL-P3b: candidate generation on the GPU instance (setup mode, driven through SSM).
# 8 candidates per prompt for the original and the GRPO (RL-P3a step-150) model; then sync and stop.
# usage on instance: bash rl_p3b_generate.sh   (env from /opt/rfb/env.sh: RFB_BUCKET, RFB_PREFIX)
set -x
cd /opt/rfb/papers/p3-adaptive-failure-synthesis
PY=../../.venv-rl/bin/python; M=Qwen/Qwen2.5-7B-Instruct; R=a09a35458c702b33eeacc393d103063234e8bc28
EV=data/rl_p3b/eval_prompts_B00.jsonl; A=runs/rl_p3b/adapter_step150; O=runs/rl_p3b/gen
mark() { echo "$(date -u +%H:%M:%S) $*" >> /opt/rfb/phases.log; }
sync_out() { aws s3 sync runs/rl_p3b/ s3://$RFB_BUCKET/$RFB_PREFIX/runs/rl_p3b/ --only-show-errors --exclude "adapter_step150/*"; cp /opt/rfb/phases.log /opt/rfb/*.log runs/rl_p3b/ 2>/dev/null; aws s3 sync runs/rl_p3b/ s3://$RFB_BUCKET/$RFB_PREFIX/runs/rl_p3b/ --only-show-errors --exclude "adapter_step150/*"; }
mkdir -p $A $O
mark P3B_start
aws s3 cp s3://$RFB_BUCKET/$RFB_PREFIX/runs/rl_p3a/final_sync/rl_p3a_grpo_7b/checkpoint-150/ $A/ --recursive --only-show-errors \
  --exclude "optimizer.pt" --exclude "rng_state.pth" --exclude "scheduler.pt" --exclude "training_args.bin" --exclude "trainer_state.json"
sha256sum $A/adapter_model.safetensors $EV > runs/rl_p3b/input_hashes.txt
$PY -m training.generate_eval --model $M --revision $R --prompts $EV --n 8 --out $O/base.jsonl > /opt/rfb/gen_base.log 2>&1
rc=$?; mark gen_base rc=$rc; [ $rc -ne 0 ] && { mark ABORT; sync_out; exit 1; }
$PY -m training.generate_eval --model $M --revision $R --prompts $EV --n 8 --adapter $A --out $O/grpo.jsonl > /opt/rfb/gen_grpo.log 2>&1
rc=$?; mark gen_grpo rc=$rc; [ $rc -ne 0 ] && { mark ABORT; sync_out; exit 1; }
nvidia-smi --query-gpu=name,memory.used --format=csv >> runs/rl_p3b/gpu.txt
sync_out && mark P3B_SYNCED
mark P3B_DONE
