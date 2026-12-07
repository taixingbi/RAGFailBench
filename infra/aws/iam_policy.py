"""Least-privilege IAM documents for a paper's GPU training instance (shared by Papers 2 and 3).

    python infra/aws/iam_policy.py --env papers/<paper>/infra/aws.env --account <id> > policy.json

Creates nothing; it only prints JSON. The permission policy allows:
- S3 object read / write / list on **one bucket prefix**;
- ``bedrock:InvokeModel`` on the **listed** foundation models (and, for ``us.`` inference
  profiles, the profile plus its underlying models);
- CloudWatch Logs on one log group.

It has no wildcard actions, and no IAM, EC2 or account-level permissions (the instance cannot
launch or modify resources). SSM Session Manager and the CloudWatch agent come from AWS managed
policies attached to the new role only.
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

PROFILE_REGIONS = ("us-east-1", "us-east-2", "us-west-2")   # where us.* cross-region profiles may route
MANAGED_POLICIES = ("arn:aws:iam::aws:policy/AmazonSSMManagedInstanceCore",
                    "arn:aws:iam::aws:policy/CloudWatchAgentServerPolicy")


def load_env(path: str | Path) -> dict[str, str]:
    env = {}
    for line in Path(path).read_text().splitlines():
        line = line.strip()
        if line and not line.startswith("#") and "=" in line:
            k, v = line.split("=", 1)
            env[k.strip()] = v.strip().strip('"')
    return env


def trust_policy() -> dict:
    return {"Version": "2012-10-17", "Statement": [{
        "Effect": "Allow", "Principal": {"Service": "ec2.amazonaws.com"}, "Action": "sts:AssumeRole"}]}


def bedrock_resources(model_ids: list[str], region: str, account: str) -> list[str]:
    res: list[str] = []
    for m in model_ids:
        if m.startswith("us."):
            base = m[3:]
            res.append(f"arn:aws:bedrock:{region}:{account}:inference-profile/{m}")
            res += [f"arn:aws:bedrock:{r}::foundation-model/{base}" for r in PROFILE_REGIONS]
        else:
            res.append(f"arn:aws:bedrock:{region}::foundation-model/{m}")
    return sorted(set(res))


def permission_policy(*, bucket: str, prefix: str, region: str, account: str, model_ids: list[str],
                      log_group: str) -> dict:
    prefix = prefix.strip("/")
    return {"Version": "2012-10-17", "Statement": [
        {"Sid": "ArtifactObjects", "Effect": "Allow",
         "Action": ["s3:GetObject", "s3:PutObject", "s3:DeleteObject"],
         "Resource": [f"arn:aws:s3:::{bucket}/{prefix}/*"]},
        {"Sid": "ArtifactList", "Effect": "Allow", "Action": ["s3:ListBucket"],
         "Resource": [f"arn:aws:s3:::{bucket}"], "Condition": {"StringLike": {"s3:prefix": [f"{prefix}/*", prefix]}}},
        {"Sid": "BedrockInvokeListedModels", "Effect": "Allow",
         "Action": ["bedrock:InvokeModel"], "Resource": bedrock_resources(model_ids, region, account)},
        {"Sid": "Logs", "Effect": "Allow",
         "Action": ["logs:CreateLogStream", "logs:PutLogEvents", "logs:DescribeLogStreams"],
         "Resource": [f"arn:aws:logs:{region}:{account}:log-group:{log_group}:*"]},
    ]}


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--env", required=True)
    ap.add_argument("--account", required=True, help="12-digit account id (from sts get-caller-identity)")
    ap.add_argument("--kind", choices=["trust", "permissions"], default="permissions")
    a = ap.parse_args()
    env = load_env(a.env)
    if a.kind == "trust":
        print(json.dumps(trust_policy(), indent=1))
        return
    print(json.dumps(permission_policy(
        bucket=env["BUCKET"].replace("<account>", a.account), prefix=env["S3_PREFIX"], region=env["AWS_REGION"],
        account=a.account, model_ids=env["BEDROCK_MODEL_IDS"].split(","), log_group=env["LOG_GROUP"]), indent=1))


if __name__ == "__main__":
    main()
