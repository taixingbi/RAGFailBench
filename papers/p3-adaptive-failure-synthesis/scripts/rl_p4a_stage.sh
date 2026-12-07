# Paper 3 / RL-P4a on the GPU instance (setup mode, started through SSM): three independent GRPO seeds,
# RL-P3a recipe, segmented at 30/50/100/150/200 for checkpoint evaluation and early stopping; then final
# candidates (8 per prompt) of each seed's selected checkpoint on the replication set.
# usage on instance: bash rl_p4a_stage.sh     (env from /opt/rfb/env.sh: RFB_BUCKET, RFB_PREFIX)
# Control files written by the local watcher (scripts/rl_p4a_watch.sh):
#   /opt/rfb/STOP_EARLY_s<seed>   stop that seed after its current segment
#   /opt/rfb/SELECTED             lines "<seed> <step>" (dev_select rule), starts the final generation
set -x
cd /opt/rfb/papers/p3-adaptive-failure-synthesis
PY=../../.venv-rl/bin/python; M=Qwen/Qwen2.5-7B-Instruct; R=a09a35458c702b33eeacc393d103063234e8bc28
C=configs/rl/rl_p4a_7b.yaml; CK=data/rl/dev_select_ckpt_subset.jsonl; EV=data/rl_p3b/eval_prompts_B00.jsonl
W=runs/rl_p4a; DST=s3://$RFB_BUCKET/$RFB_PREFIX/runs/rl_p4a
SEEDS="11 22 33"; STEPS="30 50 100 150 200"
mark() { echo "$(date -u +%H:%M:%S) $*" >> /opt/rfb/phases.log; }
sync_all() {
  aws s3 sync $W/ $DST/ --only-show-errors --exclude "*checkpoint-*" --include "*checkpoint-30/*" \
    --include "*checkpoint-50/*" --include "*checkpoint-100/*" --include "*checkpoint-150/*" --include "*checkpoint-200/*" \
    --exclude "*optimizer.pt" --exclude "*rng_state.pth"
  cp /opt/rfb/phases.log $W/phases.log 2>/dev/null; aws s3 cp $W/phases.log $DST/phases.log --only-show-errors
}
score() {   # $1 seed, $2 step: training-reward scoring of the checkpoint samples on CPU (background)
  d=$W/ckpt/s$1_step$2; mkdir -p $d; ln -sf /opt/rfb/ledger.jsonl $d/cost_ledger.jsonl
  $PY -m training.score_samples --config $C --prompts $CK --samples $W/ckpt/s$1_step$2.jsonl \
    --out $d/s$1_step$2_scored.jsonl --run-id rl_p4a_ckpt_s$1 > /opt/rfb/score_s$1_$2.log 2>&1
  mark scored_s$1_step$2 rc=$?
  aws s3 sync $W/ckpt/ $DST/ckpt/ --only-show-errors
}
mkdir -p $W/ckpt $W/gen
mark P4A_start
for S in $SEEDS; do
  O=$W/s$S; mkdir -p $O; ln -sf /opt/rfb/ledger.jsonl $O/cost_ledger.jsonl
  RES=""
  for T in $STEPS; do
    [ -f /opt/rfb/STOP_EARLY_s$S ] && { mark s$S early_stop_before_$T; break; }
    mark s$S train_to_$T
    $PY -m training.grpo_train --config $C --seed $S --output-dir $O $RES --stop-at-step $T > /opt/rfb/train_s${S}_$T.log 2>&1
    rc=$?; mark s$S trained_$T rc=$rc
    [ $rc -ne 0 ] && { mark ABORT s$S $T; sync_all; exit 1; }
    RES="--resume"
    # a guard (KL window, non-finite loss, GPU budget, masking) may stop before T: evaluate the last saved checkpoint
    [ -f $O/STOP_REASON ] && T=$(ls -d $O/checkpoint-* | sed 's/.*checkpoint-//' | sort -n | tail -1)
    sync_all
    $PY -m training.generate_eval --model $M --revision $R --prompts $CK --n 2 --adapter $O/checkpoint-$T \
      --out $W/ckpt/s${S}_step$T.jsonl > /opt/rfb/gen_s${S}_$T.log 2>&1
    rc=$?; mark s$S gen_$T rc=$rc
    [ $rc -ne 0 ] && { mark ABORT s$S gen $T; sync_all; exit 1; }
    score $S $T &
    [ -f $O/STOP_REASON ] && { mark s$S stop_reason "$(cat $O/STOP_REASON)"; break; }
  done
done
wait
mark TRAINING_DONE
sync_all
for i in $(seq 1 120); do [ -f /opt/rfb/SELECTED ] && break; sleep 30; done
[ -f /opt/rfb/SELECTED ] || { mark ABORT no_selection; sync_all; exit 1; }
while read -r S K; do
  [ -z "$S" ] && continue
  sha256sum $W/s$S/checkpoint-$K/adapter_model.safetensors >> $W/selected_adapter_hashes.txt
  $PY -m training.generate_eval --model $M --revision $R --prompts $EV --n 8 --adapter $W/s$S/checkpoint-$K \
    --out $W/gen/s$S.jsonl > /opt/rfb/gen_final_s$S.log 2>&1
  rc=$?; mark final_gen_s$S step$K rc=$rc
  [ $rc -ne 0 ] && { mark ABORT final s$S; sync_all; exit 1; }
done < /opt/rfb/SELECTED
cp /opt/rfb/*.log $W/ 2>/dev/null
sync_all && mark P4A_SYNCED
mark P4A_DONE
# RL-P4a bug fix (post-run): the two marks above were written after the last sync, so P4A_DONE never reached
# S3 and the watcher waited until the idle alarm terminated the instance (~26 idle GPU-minutes). Upload them.
aws s3 cp /opt/rfb/phases.log $DST/phases.log --only-show-errors
