"""Shared AWS tooling (infra/aws): least-privilege policy, dry-run safety, approval refusals.

A fake ``aws`` executable on PATH records every call, so the tests prove that dry-run mode makes
no mutating call and that the scripts refuse to execute without the phase's explicit approval.
"""

import json
import os
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
INFRA = ROOT / "infra" / "aws"
ENV = ROOT / "papers" / "p3-adaptive-failure-synthesis" / "infra" / "aws.env"
sys.path.insert(0, str(INFRA))

import iam_policy  # noqa: E402


@pytest.fixture()
def fake_aws(tmp_path):
    log = tmp_path / "aws_calls.log"
    bin_dir = tmp_path / "bin"
    bin_dir.mkdir()
    exe = bin_dir / "aws"
    exe.write_text(f"#!/bin/bash\necho \"$@\" >> {log}\ncase \"$2\" in describe-*) echo '';; *) echo '';; esac\n")
    exe.chmod(0o755)
    env = {**os.environ, "PATH": f"{bin_dir}:{os.environ['PATH']}"}
    return env, log


def run(script, *args, env):
    return subprocess.run(["bash", str(INFRA / script), "--env", str(ENV), *args], capture_output=True, text=True,
                          env=env, cwd=ROOT)


def calls(log: Path) -> list[str]:
    return log.read_text().splitlines() if log.exists() else []


def test_policy_is_least_privilege():
    env = iam_policy.load_env(ENV)
    pol = iam_policy.permission_policy(bucket="b", prefix=env["S3_PREFIX"], region="us-east-1", account="123456789012",
                                       model_ids=env["BEDROCK_MODEL_IDS"].split(","), log_group=env["LOG_GROUP"])
    actions = [a for s in pol["Statement"] for a in s["Action"]]
    assert not any("*" in a for a in actions)
    assert not any(a.split(":")[0] in ("iam", "ec2", "sts", "organizations", "budgets") for a in actions)
    resources = [r for s in pol["Statement"] for r in s["Resource"]]
    assert "*" not in resources and all(r.startswith("arn:aws:") for r in resources)
    s3 = next(s for s in pol["Statement"] if s["Sid"] == "ArtifactObjects")
    assert s3["Resource"] == ["arn:aws:s3:::b/p3rl/*"]
    bedrock = next(s for s in pol["Statement"] if s["Sid"] == "BedrockInvokeListedModels")
    assert bedrock["Action"] == ["bedrock:InvokeModel"]
    n_models = len(env["BEDROCK_MODEL_IDS"].split(","))
    assert len(bedrock["Resource"]) == n_models and all("foundation-model/" in r for r in bedrock["Resource"])
    assert iam_policy.trust_policy()["Statement"][0]["Principal"] == {"Service": "ec2.amazonaws.com"}


def test_inference_profile_resources():
    res = iam_policy.bedrock_resources(["us.meta.llama3-3-70b-instruct-v1:0"], "us-east-1", "123456789012")
    assert any("inference-profile/us.meta" in r for r in res) and sum("foundation-model" in r for r in res) == 3


@pytest.mark.parametrize("script,args", [
    ("setup_account.sh", []),
    ("launch.sh", ["--config", "configs/rl/pilot_7b.yaml"]),
])
def test_dry_run_makes_no_aws_calls(fake_aws, script, args):
    env, log = fake_aws
    p = run(script, *args, env=env)
    assert p.returncode == 0, p.stderr
    assert "DRY-RUN: aws" in p.stdout
    assert calls(log) == []                      # nothing, not even read-only, before approval


def test_head_bundle_warns_on_uncommitted_paths(fake_aws, tmp_path):
    env, log = fake_aws
    text = ENV.read_text().replace('BUNDLE_PATHS="', 'BUNDLE_PATHS="not/committed/anywhere.jsonl ', 1)
    env_file = tmp_path / "aws.env"
    env_file.write_text(text)
    p = subprocess.run(["bash", str(INFRA / "launch.sh"), "--env", str(env_file), "--config", "configs/rl/pilot_7b.yaml"],
                       capture_output=True, text=True, env=env, cwd=ROOT)
    assert p.returncode == 0, p.stderr
    assert "not in HEAD" in p.stderr and "not/committed/anywhere.jsonl" in p.stderr
    assert calls(log) == []


def test_teardown_dry_run_only_reads(fake_aws):
    env, log = fake_aws
    p = run("teardown.sh", env=env)
    assert p.returncode == 0, p.stderr
    ops = [c.split()[1] for c in calls(log)]
    assert ops and all(op.startswith("describe-") for op in ops)


@pytest.mark.parametrize("args", [["--execute"], ["--execute", "--approved", "RL-P3"]])
def test_execution_requires_matching_approval(fake_aws, args):
    env, log = fake_aws
    for script, extra in (("setup_account.sh", []), ("launch.sh", ["--config", "x"]), ("teardown.sh", [])):
        p = run(script, *extra, *args, env=env)
        assert p.returncode == 3 and "refusing to execute" in p.stderr
    assert calls(log) == []


def test_launch_hours_bounded(fake_aws):
    env, _ = fake_aws
    assert run("launch.sh", "--config", "x", "--max-hours", "999", env=env).returncode == 2


def test_user_data_has_dead_man_switch_first():
    text = (INFRA / "user_data.sh.tmpl").read_text()
    lines = [line for line in text.splitlines() if line and not line.startswith("#")]
    assert any("shutdown -h +@MAX_MINUTES@" in line for line in lines[:4])
    assert "requirements-rl-train.txt" in text and "run_job.sh" in text


def test_run_job_always_syncs_and_shuts_down():
    text = (INFRA / "run_job.sh").read_text()
    assert "trap finish EXIT" in text and "shutdown -h now" in text and "timeout" in text
    assert "ledger/cost_ledger.jsonl" in text


def test_lib_ro_refuses_mutations(fake_aws):
    env, log = fake_aws
    p = subprocess.run(["bash", "-c", f"source {INFRA}/lib.sh; parse_common_args --env {ENV}; ro ec2 run-instances"],
                       capture_output=True, text=True, env=env, cwd=ROOT)
    assert p.returncode == 4 and calls(log) == []


def test_preflight_refuses_non_read_only(monkeypatch):
    import preflight_gpu
    with pytest.raises(PermissionError):
        preflight_gpu.aws({"AWS_REGION": "us-east-1"}, "ec2", "run-instances")
    assert preflight_gpu.mask("arn:aws:iam::123456789012:role/x") == "arn:aws:iam::********9012:role/x"
