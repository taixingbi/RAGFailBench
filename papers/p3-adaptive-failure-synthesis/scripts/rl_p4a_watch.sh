#!/bin/bash
# Paper 3 / RL-P4a local watcher (CPU): evaluates each checkpoint as soon as its scored samples reach S3,
# applies the pre-registered early-stopping rule (training/stability.py) and writes STOP_EARLY_s<seed> on the
# instance; after training, selects one checkpoint per seed on dev_select and writes SELECTED; when the
# instance reports P4A_DONE (or ABORT), syncs results and terminates the instance (teardown.sh).
# usage (from the paper folder): bash scripts/rl_p4a_watch.sh <instance-id>
set -u
ID=$1; HERE=$(pwd); PY=../../../.venv-p3-cpu/bin/python; SSM="bash scripts/ssm_run.sh"
export HF_HUB_DISABLE_IMPLICIT_TOKEN=1
B=ragfailbench-p3-rl-$(aws sts get-caller-identity --profile research-admin --query Account --output text)-use1
S3=s3://$B/p3rl/runs/rl_p4a; L=data/rl_p4a/instance; mkdir -p $L/ckpt reports/rl_p4a
log() { echo "$(date -u +%H:%M:%S) $*" | tee -a reports/rl_p4a/watch.log; }
done_ck() { grep -q "\"step\": $2," reports/rl_p4a/checkpoints_s$1.jsonl 2>/dev/null; }
phases() { aws s3 cp $S3/phases.log - --profile research-admin 2>/dev/null; }
selected=0
while true; do
  for S in 11 22 33; do for T in 30 50 100 150 200; do
    done_ck $S $T && continue
    f=s${S}_step$T/s${S}_step${T}_scored.jsonl
    aws s3 cp $S3/ckpt/$f $L/ckpt/$f --profile research-admin --only-show-errors 2>/dev/null || continue
    aws s3 cp $S3/s$S/log_history.json $L/s${S}_log_history.json --profile research-admin --only-show-errors
    $PY scripts/rl_p4_analysis.py ckpt --seed $S --step $T --scored $L/ckpt/$f --log-history $L/s${S}_log_history.json \
      > $L/ckpt/s${S}_step$T.analysis.txt 2>&1 || { log "ckpt analysis failed s$S $T"; continue; }
    stop=$($PY -c "import sys;sys.path.insert(0,'.');sys.path.insert(0,'scripts');import rl_p4_analysis as A;from training.stability import checkpoint_early_stop as c;r=c(A.ckpt_history($S));print(int(r['stop']),'|'.join(r['reasons']))")
    log "s$S step$T evaluated; early_stop=$stop"
    [ "${stop%% *}" = "1" ] && { $SSM $ID 30 "touch /opt/rfb/STOP_EARLY_s$S" > /dev/null; log "STOP_EARLY_s$S written"; }
  done; done
  P=$(phases)
  if echo "$P" | grep -q ABORT; then log "instance ABORT: $(echo "$P" | grep ABORT)"; break; fi
  if [ $selected -eq 0 ] && echo "$P" | grep -q TRAINING_DONE; then
    pending=0
    for S in 11 22 33; do
      last=$(echo "$P" | grep "^.* s$S gen_" | tail -1 | sed 's/.*gen_\([0-9]*\).*/\1/')
      [ -n "$last" ] && ! done_ck $S $last && pending=1
    done
    if [ $pending -eq 0 ]; then
      $PY scripts/rl_p4_analysis.py select > reports/rl_p4a/select.out 2>&1
      $PY -c "import json;s=json.load(open('reports/rl_p4a/selection.json'));open('reports/rl_p4a/SELECTED','w').write(''.join(f\"{k[1:]} {v['selected_step']}\\n\" for k,v in s.items()))"
      b64=$(base64 < reports/rl_p4a/SELECTED | tr -d '\n')
      $SSM $ID 30 "echo $b64 | base64 -d > /opt/rfb/SELECTED; cat /opt/rfb/SELECTED" | tee -a reports/rl_p4a/watch.log
      selected=1; log "SELECTED written"
    fi
  fi
  echo "$P" | grep -q P4A_DONE && { log "P4A_DONE"; break; }
  sleep 60
done
aws s3 sync $S3/ data/rl_p4a/instance_run/ --profile research-admin --only-show-errors --exclude "*checkpoint-*" --exclude "*rollouts.jsonl"
(cd ../.. && bash infra/aws/teardown.sh --env papers/p3-adaptive-failure-synthesis/infra/aws.env --execute --approved RL-P4a > /dev/null 2>&1)
log "teardown done: $(aws ec2 describe-instances --profile research-admin --region us-east-1 --instance-ids $ID --query 'Reservations[].Instances[].State.Name' --output text)"
