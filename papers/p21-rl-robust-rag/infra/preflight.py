"""Read-only AWS preflight for Paper 2.1 GPU work.

    make preflight                       # from papers/p21-rl-robust-rag/
    make preflight AWS_PROFILE=x AWS_REGION=y

Checks identity, G/VT vCPU quotas and current usage, g6e offerings and specs, Deep Learning AMIs,
on-demand and spot prices, and the project cost estimate. Writes a report to
infra/preflight-out/ (git-ignored) and, if the quota is short, a quota request for approval.

Safety:
- Every AWS call goes through ``aws()``, which refuses anything that is not a read
  (get-*, list-*, describe-*). Nothing is created, changed or requested.
- No credentials are read or printed; account IDs are masked unless --no-mask.
"""

from __future__ import annotations

import argparse
import json
import os
import re
import statistics
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

HERE = Path(__file__).resolve().parent
OUT_DIR = HERE / "preflight-out"
READ_ONLY = re.compile(r"^(get|list|describe)-")
ACCOUNT_RE = re.compile(r"\b(\d{8})(\d{4})\b")


class PreflightError(Exception):
    pass


# --------------------------------------------------------------------------- #
# Settings
# --------------------------------------------------------------------------- #


def load_env_file(path: Path) -> dict[str, str]:
    values: dict[str, str] = {}
    if not path.is_file():
        return values
    for line in path.read_text().splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, val = line.split("=", 1)
        values[key.strip()] = val.strip()
    return values


def settings() -> dict[str, str]:
    """aws.env < aws.local.env < environment variables (Make passes overrides as env)."""
    cfg = load_env_file(HERE / "aws.env")
    cfg.update(load_env_file(HERE / "aws.local.env"))
    for key in list(cfg) + ["EXPECTED_ACCOUNT_ID"]:
        if os.environ.get(key):
            cfg[key] = os.environ[key]
    return cfg


# --------------------------------------------------------------------------- #
# AWS access (read-only)
# --------------------------------------------------------------------------- #


def aws(cfg: dict[str, str], service: str, operation: str, *args: str, region: str | None = None):
    if not READ_ONLY.match(operation):
        raise PreflightError(f"refusing non-read-only call: {service} {operation}")
    cmd = [
        "aws", service, operation, *args,
        "--profile", cfg["AWS_PROFILE"],
        "--region", region or cfg["AWS_REGION"],
        "--output", "json",
    ]
    # --profile alone decides the identity: drop credential / profile variables from the env
    drop = {"AWS_ACCESS_KEY_ID", "AWS_SECRET_ACCESS_KEY", "AWS_SESSION_TOKEN", "AWS_PROFILE",
            "AWS_DEFAULT_PROFILE", "AWS_REGION", "AWS_DEFAULT_REGION"}
    env = {k: v for k, v in os.environ.items() if k not in drop}
    env["AWS_PAGER"] = ""
    proc = subprocess.run(cmd, capture_output=True, text=True, env=env, timeout=120)
    if proc.returncode != 0:
        raise PreflightError(f"{service} {operation} failed: {mask(proc.stderr.strip())[:400]}")
    return json.loads(proc.stdout or "null")


MASK = True


def mask(text: str) -> str:
    return ACCOUNT_RE.sub(lambda m: "********" + m.group(2), text) if MASK else text


# --------------------------------------------------------------------------- #
# Checks
# --------------------------------------------------------------------------- #


def check_identity(cfg: dict[str, str]) -> dict:
    try:
        ident = aws(cfg, "sts", "get-caller-identity")
    except PreflightError as exc:
        raise PreflightError(
            f"{exc}\n\nAuthentication failed for profile '{cfg['AWS_PROFILE']}'. To fix:\n"
            f"  1. Check the source credentials: aws sts get-caller-identity --profile research-user\n"
            f"     (if they are missing or invalid, re-enter the existing keys with\n"
            f"      aws configure --profile research-user; do not create new admin users or keys)\n"
            f"  2. The '{cfg['AWS_PROFILE']}' profile assumes the role automatically through\n"
            f"     source_profile; to test the role by hand:\n"
            f"     aws sts assume-role --role-arn arn:aws:iam::<ACCOUNT_ID>:role/{cfg['EXPECTED_ROLE_NAME']} \\\n"
            f"         --role-session-name p21-preflight --duration-seconds 43200 --profile research-user\n"
            f"  3. Re-run: make preflight"
        ) from exc
    arn = ident["Arn"]
    role_match = re.search(r":assumed-role/([^/]+)/", arn)
    role = role_match.group(1) if role_match else None
    result = {
        "profile": cfg["AWS_PROFILE"],
        "region": cfg["AWS_REGION"],
        "account": mask(ident["Account"]),
        "arn": mask(arn),
        "assumed_role": role,
        "role_ok": role == cfg["EXPECTED_ROLE_NAME"],
        "account_ok": None,
    }
    expected = cfg.get("EXPECTED_ACCOUNT_ID")
    if expected:
        result["account_ok"] = ident["Account"] == expected
    if not result["role_ok"]:
        raise PreflightError(
            f"active identity {result['arn']} is not the role {cfg['EXPECTED_ROLE_NAME']}"
        )
    if result["account_ok"] is False:
        raise PreflightError(f"account {result['account']} differs from EXPECTED_ACCOUNT_ID")
    return result


def vcpus_of(cfg, types: list[str]) -> dict[str, int]:
    if not types:
        return {}
    data = aws(cfg, "ec2", "describe-instance-types", "--instance-types", *sorted(set(types)))
    return {t["InstanceType"]: t["VCpuInfo"]["DefaultVCpus"] for t in data["InstanceTypes"]}


def check_quotas(cfg: dict[str, str]) -> dict:
    out = {}
    for label, code in (("on_demand", cfg["QUOTA_ON_DEMAND_G_VT"]), ("spot", cfg["QUOTA_SPOT_G_VT"])):
        q = aws(cfg, "service-quotas", "get-service-quota", "--service-code", "ec2", "--quota-code", code)["Quota"]
        try:
            default = aws(
                cfg, "service-quotas", "get-aws-default-service-quota",
                "--service-code", "ec2", "--quota-code", code,
            )["Quota"]["Value"]
        except PreflightError:
            default = None
        history = aws(
            cfg, "service-quotas", "list-requested-service-quota-change-history-by-quota",
            "--service-code", "ec2", "--quota-code", code,
        ).get("RequestedQuotas", [])
        pending = [
            {"desired": h["DesiredValue"], "status": h["Status"], "created": h.get("Created")}
            for h in history if h["Status"] in ("PENDING", "CASE_OPENED")
        ]
        out[label] = {
            "code": code, "name": q["QuotaName"], "value": q["Value"], "default": default,
            "adjustable": q.get("Adjustable"), "pending_requests": pending,
        }

    # Current usage: running / pending G and VT instances (on-demand and spot both count vCPUs)
    res = aws(
        cfg, "ec2", "describe-instances",
        "--filters", "Name=instance-type,Values=g*,vt*",
        "Name=instance-state-name,Values=pending,running",
    )
    instances = [i for r in res["Reservations"] for i in r["Instances"]]
    vc = vcpus_of(cfg, [i["InstanceType"] for i in instances])
    od_used = sum(vc[i["InstanceType"]] for i in instances if i.get("InstanceLifecycle") != "spot")
    spot_used = sum(vc[i["InstanceType"]] for i in instances if i.get("InstanceLifecycle") == "spot")
    spot_req = aws(
        cfg, "ec2", "describe-spot-instance-requests",
        "--filters", "Name=state,Values=open,active",
    ).get("SpotInstanceRequests", [])
    spot_req = [r for r in spot_req if r.get("LaunchSpecification", {}).get("InstanceType", "").startswith(("g", "vt"))]
    out["on_demand"]["used_vcpus"] = od_used
    out["spot"]["used_vcpus"] = spot_used
    out["spot"]["open_or_active_requests"] = len(spot_req)
    out["running_gpu_instances"] = [
        {"type": i["InstanceType"], "lifecycle": i.get("InstanceLifecycle", "on-demand"), "state": i["State"]["Name"]}
        for i in instances
    ]
    for label in ("on_demand", "spot"):
        q = out[label]
        q["remaining_vcpus"] = q["value"] - q["used_vcpus"]
    return out


def check_instances(cfg: dict[str, str]) -> dict:
    types = cfg["INSTANCE_TYPES"].split(",")
    specs = aws(cfg, "ec2", "describe-instance-types", "--instance-types", *types)["InstanceTypes"]
    offers = aws(
        cfg, "ec2", "describe-instance-type-offerings", "--location-type", "availability-zone",
        "--filters", f"Name=instance-type,Values={','.join(types)}",
    )["InstanceTypeOfferings"]
    out = {}
    for s in specs:
        t = s["InstanceType"]
        gpu = s.get("GpuInfo", {}).get("Gpus", [{}])[0]
        storage = s.get("InstanceStorageInfo") or {}
        out[t] = {
            "vcpus": s["VCpuInfo"]["DefaultVCpus"],
            "memory_gib": s["MemoryInfo"]["SizeInMiB"] / 1024,
            "gpu": f"{gpu.get('Count')}x {gpu.get('Manufacturer')} {gpu.get('Name')}",
            "gpu_memory_gib": gpu.get("MemoryInfo", {}).get("SizeInMiB", 0) / 1024,
            "local_nvme_gb": storage.get("TotalSizeInGB"),
            "azs": sorted(o["Location"] for o in offers if o["InstanceType"] == t),
        }
    return out


def check_amis(cfg: dict[str, str]) -> dict:
    prefix = cfg["DLAMI_PREFIX"]
    names = []
    token = None
    while True:
        args = ["--path", "/aws/service/deeplearning/ami/x86_64", "--recursive"]
        if token:
            args += ["--next-token", token]
        page = aws(cfg, "ssm", "get-parameters-by-path", *args)
        names += [p["Name"] for p in page["Parameters"]]
        token = page.get("NextToken")
        if not token:
            break
    candidates = sorted(n for n in names if n.startswith(prefix) and n.endswith("/latest/ami-id"))

    def version_key(name: str):
        m = re.search(r"pytorch-(\d+)\.(\d+)-ubuntu-(\d+)\.(\d+)", name)
        return tuple(int(x) for x in m.groups()) if m else (0, 0, 0, 0)

    candidates = sorted(candidates, key=version_key, reverse=True)[:4]
    params = aws(cfg, "ssm", "get-parameters", "--names", *candidates)["Parameters"]
    ids = {p["Name"]: p["Value"] for p in params}
    images = aws(cfg, "ec2", "describe-images", "--image-ids", *ids.values())["Images"]
    by_id = {i["ImageId"]: i for i in images}
    out = []
    for name in candidates:
        img = by_id.get(ids.get(name, ""), {})
        m = re.search(r"pytorch-([\d.]+)-ubuntu-([\d.]+)", name)
        out.append({
            "pytorch": m.group(1) if m else "?",
            "ubuntu": m.group(2) if m else "?",
            "ami_id": ids.get(name),
            "name": img.get("Name"),
            "created": img.get("CreationDate"),
            "deprecation": img.get("DeprecationTime"),
            "ena": img.get("EnaSupport"),
            "ssm_parameter": name,
        })
    return {"candidates": out}


def check_prices(cfg: dict[str, str]) -> dict:
    out = {}
    start = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%S")
    for t in cfg["INSTANCE_TYPES"].split(","):
        products = aws(
            cfg, "pricing", "get-products", "--service-code", "AmazonEC2",
            "--filters",
            f"Type=TERM_MATCH,Field=instanceType,Value={t}",
            "Type=TERM_MATCH,Field=location,Value=US East (N. Virginia)",
            "Type=TERM_MATCH,Field=operatingSystem,Value=Linux",
            "Type=TERM_MATCH,Field=tenancy,Value=Shared",
            "Type=TERM_MATCH,Field=preInstalledSw,Value=NA",
            "Type=TERM_MATCH,Field=capacitystatus,Value=Used",
            region="us-east-1",  # the Pricing API endpoint
        )["PriceList"]
        od = None
        for raw in products:
            p = json.loads(raw)
            for term in p.get("terms", {}).get("OnDemand", {}).values():
                for dim in term["priceDimensions"].values():
                    od = float(dim["pricePerUnit"]["USD"])
        spot = aws(
            cfg, "ec2", "describe-spot-price-history", "--instance-types", t,
            "--product-descriptions", "Linux/UNIX", "--start-time", start,
        )["SpotPriceHistory"]
        by_az = {s["AvailabilityZone"]: float(s["SpotPrice"]) for s in spot}
        out[t] = {
            "on_demand_usd_h": od,
            "spot_usd_h_by_az": dict(sorted(by_az.items())),
            "spot_usd_h_min": min(by_az.values()) if by_az else None,
            "spot_usd_h_median": statistics.median(by_az.values()) if by_az else None,
            "spot_discount_vs_od": (1 - statistics.median(by_az.values()) / od) if by_az and od else None,
        }
    if cfg["AWS_REGION"] != "us-east-1":
        out["note"] = "on-demand prices are for us-east-1; adjust the location filter for other regions"
    return out


def estimate_costs(cfg: dict[str, str], prices: dict) -> dict:
    f = lambda k: float(cfg[k])  # noqa: E731
    est = {}
    for t, p in prices.items():
        if not isinstance(p, dict) or p.get("on_demand_usd_h") is None:
            continue
        od, spot = p["on_demand_usd_h"], p["spot_usd_h_median"] or p["on_demand_usd_h"]
        row = {}
        for level in ("LOW", "HIGH"):
            hours = f(f"GPU_HOURS_{level}")
            fixed = (
                f("EBS_GB") * f("EBS_USD_PER_GB_MONTH") * f(f"PROJECT_MONTHS_{level}")
                + f(f"OTHER_AWS_USD_{level}") + f(f"BEDROCK_USD_{level}")
            )
            gpu_od = hours * od
            gpu_mixed = hours * (1 - f("SPOT_SHARE_OF_HOURS")) * od + hours * f("SPOT_SHARE_OF_HOURS") * spot
            row[level.lower()] = {
                "gpu_hours": hours,
                "gpu_usd_on_demand": round(gpu_od, 0),
                "gpu_usd_with_spot": round(gpu_mixed, 0),
                "non_gpu_usd": round(fixed, 0),
                "total_usd_on_demand": round(gpu_od + fixed, 0),
                "total_usd_with_spot": round(gpu_mixed + fixed, 0),
            }
        est[t] = row
    return est


def quota_request(cfg: dict[str, str], quotas: dict) -> dict | None:
    target = float(cfg["TARGET_GPU_VCPUS"])
    needed = []
    for label in ("on_demand", "spot"):
        q = quotas[label]
        if q["value"] < target and not q["pending_requests"]:
            needed.append((label, q))
    if not needed:
        return None
    lines = [
        "# Prepared GPU quota increase request — NOT submitted",
        "",
        "Submitting needs the author's explicit approval. Each command creates a support case",
        "with AWS (free); approval can take hours to days. Run only the lines that are approved.",
        "",
        "```bash",
    ]
    for label, q in needed:
        lines += [
            f"# {q['name']} ({q['code']}): current {q['value']:g} vCPU -> requested {target:g} vCPU",
            f"aws service-quotas request-service-quota-increase --service-code ec2 \\",
            f"    --quota-code {q['code']} --desired-value {target:g} \\",
            f"    --profile {cfg['AWS_PROFILE']} --region {cfg['AWS_REGION']}",
            "",
        ]
    lines += ["```", "", "Check status afterwards (read-only):", "", "```bash"]
    for _, q in needed:
        lines.append(
            f"aws service-quotas list-requested-service-quota-change-history-by-quota "
            f"--service-code ec2 --quota-code {q['code']} --profile {cfg['AWS_PROFILE']} --region {cfg['AWS_REGION']}"
        )
    lines += ["```", ""]
    return {"quotas": [q["code"] for _, q in needed], "target_vcpus": target, "markdown": "\n".join(lines)}


# --------------------------------------------------------------------------- #
# Report
# --------------------------------------------------------------------------- #


def render(report: dict) -> str:
    i, q = report["identity"], report["quotas"]
    L = [
        f"# AWS preflight — {report['timestamp']}",
        "",
        "Read-only. Nothing was created, changed or requested.",
        "",
        "## Identity",
        f"- profile `{i['profile']}`, region `{i['region']}`",
        f"- {i['arn']}",
        f"- role matches `{report['settings']['EXPECTED_ROLE_NAME']}`: {'yes' if i['role_ok'] else 'NO'}; "
        f"account matches EXPECTED_ACCOUNT_ID: "
        + {True: "yes", False: "NO", None: "not configured (set it in infra/aws.local.env)"}[i["account_ok"]],
        "",
        "## G and VT vCPU quotas",
        "| Quota | Code | Value | Default | Used | Remaining | Pending requests |",
        "|---|---|---|---|---|---|---|",
    ]
    for label in ("on_demand", "spot"):
        x = q[label]
        L.append(
            f"| {x['name']} | {x['code']} | {x['value']:g} | {x['default'] if x['default'] is not None else '?'} | "
            f"{x['used_vcpus']} | {x['remaining_vcpus']:g} | {len(x['pending_requests'])} |"
        )
    L += [f"- running G/VT instances: {len(q['running_gpu_instances'])}; open/active GPU spot requests: {q['spot']['open_or_active_requests']}", ""]
    L += ["## Instance types", "| Type | vCPU | RAM GiB | GPU | GPU GiB | Local NVMe GB | AZs | Fits on-demand quota now |", "|---|---|---|---|---|---|---|---|"]
    for t, s in report["instances"].items():
        fits = s["vcpus"] <= q["on_demand"]["remaining_vcpus"]
        L.append(
            f"| {t} | {s['vcpus']} | {s['memory_gib']:g} | {s['gpu']} | {s['gpu_memory_gib']:g} | "
            f"{s['local_nvme_gb']} | {', '.join(s['azs'])} | {'yes' if fits else 'no'} |"
        )
    L += ["", "## Deep Learning AMIs (newest PyTorch, OSS NVIDIA driver)", "| PyTorch | Ubuntu | AMI | Created | Deprecation |", "|---|---|---|---|---|"]
    for a in report["amis"]["candidates"]:
        L.append(f"| {a['pytorch']} | {a['ubuntu']} | {a['ami_id']} | {(a['created'] or '')[:10]} | {(a['deprecation'] or '')[:10]} |")
    L += ["", "## Prices (USD per hour, Linux, us-east-1)", "| Type | On-demand | Spot min | Spot median | Spot discount | Spot by AZ |", "|---|---|---|---|---|---|"]
    for t, p in report["prices"].items():
        if not isinstance(p, dict):
            continue
        disc = p["spot_discount_vs_od"]
        L.append(
            f"| {t} | {p['on_demand_usd_h']:.4f} | {p['spot_usd_h_min']:.4f} | {p['spot_usd_h_median']:.4f} | "
            f"{disc:.0%} | {', '.join(f'{k[-1]}: {v:.3f}' for k, v in p['spot_usd_h_by_az'].items())} |"
        )
    L += ["", "## Estimated project cost (P2–P5)", "| Type | GPU-h | GPU on-demand | GPU with spot share | Non-GPU (EBS, S3, CloudWatch, Bedrock) | Total on-demand | Total with spot |", "|---|---|---|---|---|---|---|"]
    for t, row in report["costs"].items():
        for level, r in row.items():
            L.append(
                f"| {t} ({level}) | {r['gpu_hours']:g} | ${r['gpu_usd_on_demand']:,.0f} | ${r['gpu_usd_with_spot']:,.0f} | "
                f"${r['non_gpu_usd']:,.0f} | ${r['total_usd_on_demand']:,.0f} | ${r['total_usd_with_spot']:,.0f} |"
            )
    L += ["", "## Verdict"]
    L += [f"- {v}" for v in report["verdict"]]
    L.append("")
    return "\n".join(L)


def verdict(report: dict) -> list[str]:
    q, cfg = report["quotas"], report["settings"]
    v = []
    prim = cfg["PRIMARY_INSTANCE_TYPE"]
    need = report["instances"][prim]["vcpus"]
    od_rem = q["on_demand"]["remaining_vcpus"]
    v.append(
        f"{prim} on-demand: {'can launch now' if od_rem >= need else 'BLOCKED by quota'} "
        f"({od_rem:g} vCPU free, {need} needed)."
    )
    for t, s in report["instances"].items():
        if t != prim:
            v.append(f"{t} on-demand: {'possible' if od_rem >= s['vcpus'] else 'needs a quota increase'} ({s['vcpus']} vCPU).")
    sp = q["spot"]["remaining_vcpus"]
    v.append(f"Spot: {'possible' if sp >= need else 'not possible until the spot quota is raised'} ({sp:g} vCPU free).")
    if report.get("quota_request"):
        v.append(f"Quota request prepared for {', '.join(report['quota_request']['quotas'])} → "
                 f"{report['quota_request']['target_vcpus']:g} vCPU (NOT submitted; see quota_request.md).")
    p = report["prices"].get(prim, {})
    if isinstance(p, dict) and p.get("spot_discount_vs_od") is not None and p["spot_discount_vs_od"] < 0.3:
        v.append(f"Spot is currently only {p['spot_discount_vs_od']:.0%} cheaper than on-demand for {prim}; "
                 "interruption risk may not be worth it.")
    return v


def main() -> int:
    global MASK
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--no-mask", action="store_true", help="show full account IDs in the report")
    args = ap.parse_args()
    MASK = not args.no_mask
    cfg = settings()
    report: dict = {
        "timestamp": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "settings": {k: v for k, v in cfg.items() if k != "EXPECTED_ACCOUNT_ID"},
    }
    try:
        report["identity"] = check_identity(cfg)
        print(f"identity ok: {report['identity']['arn']}", file=sys.stderr)
        report["quotas"] = check_quotas(cfg)
        report["instances"] = check_instances(cfg)
        report["amis"] = check_amis(cfg)
        report["prices"] = check_prices(cfg)
        report["costs"] = estimate_costs(cfg, report["prices"])
        report["quota_request"] = quota_request(cfg, report["quotas"])
        report["verdict"] = verdict(report)
    except PreflightError as exc:
        print(f"PREFLIGHT STOPPED: {exc}", file=sys.stderr)
        return 2

    OUT_DIR.mkdir(exist_ok=True)
    stamp = report["timestamp"].replace(":", "").replace("-", "")
    md = render(report)
    (OUT_DIR / f"preflight_{stamp}.md").write_text(md)
    (OUT_DIR / f"preflight_{stamp}.json").write_text(json.dumps(report, indent=2, default=str))
    (OUT_DIR / "preflight_latest.md").write_text(md)
    if report["quota_request"]:
        (OUT_DIR / "quota_request.md").write_text(report["quota_request"]["markdown"])
    print(md)
    return 0


if __name__ == "__main__":
    sys.exit(main())
