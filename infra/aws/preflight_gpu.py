"""Read-only GPU preflight for a paper (shared by Papers 2 and 3). Never creates or changes anything.

    python infra/aws/preflight_gpu.py --env papers/<paper>/infra/aws.env

Checks:
- identity / role;
- on-demand and spot G/VT quotas vs. the instance's vCPUs;
- running GPU instances in the account (any project) and of this project;
- instance offerings per AZ;
- current on-demand price;
- the pinned AMI (exists, not deprecated);
- whether the project's role, instance profile and bucket exist yet.

The report is written to ``<paper>/infra/preflight-out/`` (git-ignored), with account IDs masked.
"""

from __future__ import annotations

import argparse
import datetime as dt
import json
import re
import subprocess
from pathlib import Path

READ_ONLY = re.compile(r"^(describe|get|list|head)-")


def load_env(path: Path) -> dict[str, str]:
    env = {}
    for f in (path, path.with_name("aws.local.env")):
        if f.exists():
            for line in f.read_text().splitlines():
                line = line.strip()
                if line and not line.startswith("#") and "=" in line:
                    k, v = line.split("=", 1)
                    env[k.strip()] = v.strip().strip('"')
    return env


def aws(env: dict, service: str, op: str, *args: str, region: str | None = None):
    if not READ_ONLY.match(op):
        raise PermissionError(f"preflight is read-only; refused {service} {op}")
    cmd = ["aws", service, op, *args, "--region", region or env["AWS_REGION"], "--output", "json"]
    if env.get("AWS_PROFILE"):
        cmd += ["--profile", env["AWS_PROFILE"]]
    p = subprocess.run(cmd, capture_output=True, text=True)
    if p.returncode != 0:
        return {"error": p.stderr.strip().splitlines()[-1] if p.stderr.strip() else f"exit {p.returncode}"}
    return json.loads(p.stdout) if p.stdout.strip() else {}


def mask(s: str) -> str:
    return re.sub(r"\b(\d{8})(\d{4})\b", r"********\2", s)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--env", required=True)
    a = ap.parse_args()
    envp = Path(a.env)
    env = load_env(envp)
    r: dict = {"time": dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"), "project": env["PROJECT"]}
    ident = aws(env, "sts", "get-caller-identity")
    r["identity"] = mask(ident.get("Arn", str(ident)))
    r["role_ok"] = f"assumed-role/{env.get('EXPECTED_ROLE_NAME', '')}/" in ident.get("Arn", "")
    account = ident.get("Account", "")
    it = aws(env, "ec2", "describe-instance-types", "--instance-types", env["INSTANCE_TYPE"])
    t = (it.get("InstanceTypes") or [{}])[0]
    r["instance"] = {"type": env["INSTANCE_TYPE"], "vcpus": t.get("VCpuInfo", {}).get("DefaultVCpus"),
                     "gpu": (t.get("GpuInfo", {}).get("Gpus") or [{}])[0].get("Name"),
                     "gpu_mem_mib": (t.get("GpuInfo", {}).get("Gpus") or [{}])[0].get("MemoryInfo", {}).get("SizeInMiB")}
    for code, name in (("L-DB2E81BA", "on_demand_g_vt_vcpu"), ("L-3819A6DF", "spot_g_vt_vcpu")):
        q = aws(env, "service-quotas", "get-service-quota", "--service-code", "ec2", "--quota-code", code)
        r[name] = q.get("Quota", {}).get("Value", q.get("error"))
    insts = aws(env, "ec2", "describe-instances", "--filters", "Name=instance-state-name,Values=pending,running,stopping,stopped")
    all_i = [i for res in insts.get("Reservations", []) for i in res["Instances"]]
    tag = lambda i, k: next((x["Value"] for x in i.get("Tags", []) if x["Key"] == k), None)  # noqa: E731
    r["gpu_instances_in_account"] = [(i["InstanceType"], i["State"]["Name"], tag(i, "Project")) for i in all_i
                                     if i["InstanceType"].startswith(("g", "p"))]
    r["project_instances"] = [i["InstanceId"] for i in all_i if tag(i, "Project") == env["PROJECT"]]
    r["other_instances"] = [(i["InstanceType"], tag(i, "Project")) for i in all_i if tag(i, "Project") != env["PROJECT"]]
    used = sum((i.get("CpuOptions", {}).get("CoreCount", 0) * i.get("CpuOptions", {}).get("ThreadsPerCore", 1))
               for i in all_i if i["InstanceType"].startswith(("g", "vt")) and i["State"]["Name"] in ("pending", "running"))
    r["g_vt_vcpu_in_use"] = used
    q = r["on_demand_g_vt_vcpu"]
    r["fits_quota"] = isinstance(q, (int, float)) and r["instance"]["vcpus"] is not None and used + r["instance"]["vcpus"] <= q
    off = aws(env, "ec2", "describe-instance-type-offerings", "--location-type", "availability-zone",
              "--filters", f"Name=instance-type,Values={env['INSTANCE_TYPE']}")
    r["azs"] = sorted(o["Location"] for o in off.get("InstanceTypeOfferings", []))
    img = aws(env, "ec2", "describe-images", "--image-ids", env["AMI_ID"])
    im = (img.get("Images") or [{}])[0]
    r["ami"] = {"id": env["AMI_ID"], "name": im.get("Name"), "state": im.get("State"), "deprecation": im.get("DeprecationTime")}
    filters = json.dumps([{"Type": "TERM_MATCH", "Field": f, "Value": v} for f, v in (
        ("instanceType", env["INSTANCE_TYPE"]), ("regionCode", env["AWS_REGION"]), ("operatingSystem", "Linux"),
        ("tenancy", "Shared"), ("preInstalledSw", "NA"), ("capacitystatus", "Used"))])
    pr = aws(env, "pricing", "get-products", "--service-code", "AmazonEC2", "--filters", filters, region="us-east-1")
    prices = []
    for p in pr.get("PriceList", []):
        p = json.loads(p)
        for term in p["terms"]["OnDemand"].values():
            prices += [float(d["pricePerUnit"]["USD"]) for d in term["priceDimensions"].values()]
    r["on_demand_usd_per_hour"] = prices[0] if prices else None
    r["price_matches_config"] = bool(prices) and abs(prices[0] - float(env["GPU_PRICE_PER_HOUR"])) < 1e-6
    r["role_exists"] = "error" not in aws(env, "iam", "get-role", "--role-name", env["ROLE_NAME"])
    r["instance_profile_exists"] = "error" not in aws(env, "iam", "get-instance-profile", "--instance-profile-name",
                                                      env["INSTANCE_PROFILE"])
    bucket = env["BUCKET"].replace("<account>", account)
    r["bucket_exists"] = "error" not in aws(env, "s3api", "head-bucket", "--bucket", bucket)
    out = envp.parent / "preflight-out"
    out.mkdir(exist_ok=True)
    text = mask(json.dumps(r, indent=1, default=str))
    (out / "preflight_gpu_latest.json").write_text(text + "\n")
    print(text)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
