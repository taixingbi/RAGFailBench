#!/usr/bin/env bash
# Idempotent cleanup of a paper's GPU resources: terminate tagged instances, delete their idle alarms and
# leftover volumes, then verify nothing tagged is left running. The S3 bucket is kept (results).
#   infra/aws/teardown.sh --env <paper>/infra/aws.env                         # dry-run: shows what would go
#   infra/aws/teardown.sh --env ... --execute --approved RL-P2
HERE="$(cd "$(dirname "$0")" && pwd)"; source "$HERE/lib.sh"; parse_common_args "$@"
IDS="$(ro ec2 describe-instances --filters "Name=tag:Project,Values=$PROJECT" "Name=instance-state-name,Values=pending,running,stopping,stopped" --query 'Reservations[].Instances[].InstanceId' --output text)"
for id in $IDS; do
  mut ec2 terminate-instances --instance-ids "$id"
  mut cloudwatch delete-alarms --alarm-names "${PROJECT}-idle-$id"
done
VOLS="$(ro ec2 describe-volumes --filters "Name=tag:Project,Values=$PROJECT" "Name=status,Values=available" --query 'Volumes[].VolumeId' --output text)"
for v in $VOLS; do mut ec2 delete-volume --volume-id "$v"; done
if [[ $EXECUTE -eq 1 && -n "$IDS" ]]; then aws ec2 wait instance-terminated --instance-ids $IDS "${AWSFLAGS[@]}"; fi
LEFT="$(ro ec2 describe-instances --filters "Name=tag:Project,Values=$PROJECT" "Name=instance-state-name,Values=pending,running,stopping,stopped" --query 'length(Reservations[].Instances[])' --output text)"
echo "instances of $PROJECT still present: $LEFT (expected 0 after --execute)"
echo "bucket kept: ${BUCKET} (delete only with the author's explicit approval)"
