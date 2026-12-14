# Paper 3 / RL-P4R9 on the GPU instance (setup mode, started through SSM): candidate generation only.
# usage on instance: bash scripts/rl_p4r9_stage.sh      (env from /opt/rfb/env.sh: RFB_BUCKET, RFB_PREFIX)
# No Bedrock call is made here: validity scoring and reads run later on the local CPU (RL_P4R9_PROTOCOL.md §7).
# Stage-2 outputs go to a separate "sealed" prefix; only A0 and the arm chosen at stage 1 are ever downloaded.
# The instance always shuts down at the end (shutdown behaviour = terminate); the dead-man switch is set by launch.sh.
set -x
cd /opt/rfb/papers/p3-adaptive-failure-synthesis
PY=../../.venv-rl/bin/python
W=runs/rl_p4r9; DST=s3://$RFB_BUCKET/$RFB_PREFIX/runs/rl_p4r9
mark() { echo "$(date -u +%H:%M:%S) $*" >> /opt/rfb/phases.log; aws s3 cp /opt/rfb/phases.log $DST/phases.log --only-show-errors; }
finish() { mark END; shutdown -h now; }
trap finish EXIT
mkdir -p $W
mark P4R9_start
$PY scripts/rl_p4r9_data.py verify > /opt/rfb/verify.log 2>&1 || { mark ABORT manifest; exit 1; }
# smoke test: 2 questions of stage 1, every arm (kept apart; not analysis data)
$PY -m training.rl_p4r9_generate --out $W/smoke --stages stage1 --limit 2 > /opt/rfb/gen_smoke.log 2>&1 \
  || { mark ABORT smoke; aws s3 cp /opt/rfb/gen_smoke.log $DST/logs/ --only-show-errors; exit 1; }
mark smoke_ok
$PY -m training.rl_p4r9_generate --out $W/gen1 --stages stage1 > /opt/rfb/gen_stage1.log 2>&1
rc=$?; mark gen_stage1 rc=$rc
aws s3 sync $W/gen1/ $DST/gen/ --only-show-errors
[ $rc -ne 0 ] && { mark ABORT stage1; exit 1; }
$PY -m training.rl_p4r9_generate --out $W/gen2 --stages stage2 > /opt/rfb/gen_stage2.log 2>&1
rc=$?; mark gen_stage2 rc=$rc
aws s3 sync $W/gen2/ $DST/gen_sealed/ --only-show-errors
aws s3 cp /opt/rfb/ $DST/logs/ --recursive --exclude "*" --include "*.log" --only-show-errors
mark DONE
