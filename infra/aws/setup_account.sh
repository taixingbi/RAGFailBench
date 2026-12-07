#!/usr/bin/env bash
# One-time resources for a paper's GPU work: instance role + profile (NEW, least privilege), S3 bucket,
# security group without inbound rules, log group, AWS Budgets alert. Existing roles are never modified.
#   infra/aws/setup_account.sh --env <paper>/infra/aws.env                      # dry-run (default)
#   infra/aws/setup_account.sh --env ... --execute --approved RL-P2             # creates the resources
HERE="$(cd "$(dirname "$0")" && pwd)"; source "$HERE/lib.sh"; parse_common_args "$@"
ACCOUNT="$(account_id)"; BUCKET_NAME="${BUCKET/<account>/$ACCOUNT}"; TMP="$(mktemp -d)"
python3 "$HERE/iam_policy.py" --env "$ENV_FILE" --account "$ACCOUNT" --kind trust > "$TMP/trust.json"
python3 "$HERE/iam_policy.py" --env "$ENV_FILE" --account "$ACCOUNT" > "$TMP/permissions.json"
echo "# permission policy for $ROLE_NAME:"; cat "$TMP/permissions.json"

# 1) instance role and profile (new resources only)
mut iam create-role --role-name "$ROLE_NAME" --assume-role-policy-document "file://$TMP/trust.json" \
    --tags "Key=Project,Value=$PROJECT" --description "GPU training instance role for $PROJECT (least privilege)"
mut iam put-role-policy --role-name "$ROLE_NAME" --policy-name "${PROJECT}-instance" --policy-document "file://$TMP/permissions.json"
mut iam attach-role-policy --role-name "$ROLE_NAME" --policy-arn arn:aws:iam::aws:policy/AmazonSSMManagedInstanceCore
mut iam attach-role-policy --role-name "$ROLE_NAME" --policy-arn arn:aws:iam::aws:policy/CloudWatchAgentServerPolicy
mut iam create-instance-profile --instance-profile-name "$INSTANCE_PROFILE"
mut iam add-role-to-instance-profile --instance-profile-name "$INSTANCE_PROFILE" --role-name "$ROLE_NAME"

# 2) artifact bucket: versioned, encrypted, private, non-current versions expire after 30 days
mut s3api create-bucket --bucket "$BUCKET_NAME"
mut s3api put-bucket-versioning --bucket "$BUCKET_NAME" --versioning-configuration Status=Enabled
mut s3api put-bucket-encryption --bucket "$BUCKET_NAME" --server-side-encryption-configuration \
    '{"Rules":[{"ApplyServerSideEncryptionByDefault":{"SSEAlgorithm":"AES256"}}]}'
mut s3api put-public-access-block --bucket "$BUCKET_NAME" --public-access-block-configuration \
    BlockPublicAcls=true,IgnorePublicAcls=true,BlockPublicPolicy=true,RestrictPublicBuckets=true
mut s3api put-bucket-lifecycle-configuration --bucket "$BUCKET_NAME" --lifecycle-configuration \
    '{"Rules":[{"ID":"expire-noncurrent","Status":"Enabled","Filter":{"Prefix":""},"NoncurrentVersionExpiration":{"NoncurrentDays":30},"AbortIncompleteMultipartUpload":{"DaysAfterInitiation":7}}]}'
mut s3api put-bucket-tagging --bucket "$BUCKET_NAME" --tagging "TagSet=[{Key=Project,Value=$PROJECT}]"

# 3) security group: no inbound rules (access via SSM only), default all-outbound
mut ec2 create-security-group --group-name "${PROJECT}-noinbound" --description "no inbound; SSM only" \
    --tag-specifications "ResourceType=security-group,Tags=[{Key=Project,Value=$PROJECT}]"

# 4) log group with 30-day retention
mut logs create-log-group --log-group-name "$LOG_GROUP" --tags "Project=$PROJECT"
mut logs put-retention-policy --log-group-name "$LOG_GROUP" --retention-in-days 30

# 5) AWS Budgets: cost budget for the phase cap, filtered by the Project tag, alerts at 50/80/100 %
[[ -n "${NOTIFY_EMAIL:-}" ]] || echo "note: set NOTIFY_EMAIL in $(dirname "$ENV_FILE")/aws.local.env before --execute"
cat > "$TMP/budget.json" <<JSON
{"BudgetName":"$BUDGET_NAME","BudgetLimit":{"Amount":"$PHASE_CAP_USD","Unit":"USD"},"TimeUnit":"MONTHLY",
 "BudgetType":"COST","CostFilters":{"TagKeyValue":["user:Project\$$PROJECT"]}}
JSON
NOTES=""
for pct in 50 80 100; do
  NOTES+="{\"Notification\":{\"NotificationType\":\"ACTUAL\",\"ComparisonOperator\":\"GREATER_THAN\",\"Threshold\":$pct,\"ThresholdType\":\"PERCENTAGE\"},\"Subscribers\":[{\"SubscriptionType\":\"EMAIL\",\"Address\":\"${NOTIFY_EMAIL:-<set NOTIFY_EMAIL>}\"}]},"
done
echo "[${NOTES%,}]" > "$TMP/notifications.json"
if [[ -n "${NOTIFY_EMAIL:-}" ]]; then
  mut budgets create-budget --account-id "$ACCOUNT" --budget "file://$TMP/budget.json" \
      --notifications-with-subscribers "file://$TMP/notifications.json"
else
  # no e-mail address configured: budget without notifications (visible in the console); the
  # application-level guards and the dead-man switch still enforce the cap
  mut budgets create-budget --account-id "$ACCOUNT" --budget "file://$TMP/budget.json"
fi
echo "note: the user:Project cost-allocation tag must be active in Billing for the budget filter to match."
