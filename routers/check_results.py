#!/usr/bin/env python3
"""Evaluate paired router benchmarks offline."""

import argparse
import json
import math
from pathlib import Path
from statistics import median

TARGETS_MBPS = {"ipv4_1400": 3800, "ipsec_1400": 600, "ipsec_imix": 480}
INTEROP = ("ipv4", "ipv6", "vlan_tagging", "ikev2_setup", "ipsec_rekey")
PEERS = ("cisco", "independent")
TASKS = ("local_provisioning", "route_inspection", "config_export_restore", "signed_upgrade_rollback")


def samples(record, name):
    values = record[name]
    if not isinstance(values, list) or len(values) < 3 or any(
        type(value) not in (int, float) or not math.isfinite(value) or value <= 0
        for value in values
    ):
        raise ValueError(f"{name} needs at least three positive finite readings")
    return values


def passes(record, cases):
    outcomes = [record[case] for case in cases]
    if any(type(outcome) is not bool for outcome in outcomes):
        raise ValueError("case outcomes must be booleans")
    return all(outcomes)


def summarize(record):
    for key in ("model", "firmware", "profile"):
        if not isinstance(record[key], str) or not record[key].strip():
            raise ValueError(f"{key} must be nonempty text")

    throughput = {}
    for name in TARGETS_MBPS:
        workload = record["throughput"][name]
        goodput = samples(workload, "goodput_mbps")
        losses = workload["loss_packets"]
        if not isinstance(losses, list) or len(losses) != len(goodput) or any(
            type(loss) is not int or loss < 0 for loss in losses
        ):
            raise ValueError(f"{name} needs one nonnegative loss count per trial")
        throughput[name] = {"median_mbps": median(goodput), "lossless": not any(losses)}

    p50 = samples(record, "p50_us")
    p99 = samples(record, "p99_us")
    if any(low > high for low, high in zip(p50, p99, strict=True)):
        raise ValueError("p50 latency must be at most p99 latency for each trial")

    # Materialize both peer results so malformed input is rejected even when one peer fails.
    peer_passes = [passes(record["interop"][peer], INTEROP) for peer in PEERS]
    return {
        "throughput": throughput,
        "p50_us": median(p50),
        "p99_us": median(p99),
        "idle_w": median(samples(record, "idle_w")),
        "loaded_w": median(samples(record, "loaded_w")),
        "management_seconds": median(
            sum(trial)
            for trial in zip(*(samples(record["task_seconds"], task) for task in TASKS), strict=True)
        ),
        "interop_pass": all(peer_passes),
        "management_pass": passes(record["management"], TASKS),
    }


def evaluate(data):
    if type(data["synthetic"]) is not bool:
        raise ValueError("synthetic must be a boolean")
    reference, candidate = (data[name] for name in ("reference", "candidate"))
    baseline = summarize(reference)
    result = summarize(candidate)
    if reference["profile"] != candidate["profile"]:
        raise ValueError("reference and candidate must use the same test profile")

    throughput = {}
    for name, minimum in TARGETS_MBPS.items():
        ref = baseline["throughput"][name]
        measured = result["throughput"][name]
        throughput[name] = {
            "reference": ref,
            "candidate": measured,
            "minimum_mbps": minimum,
            "target_pass": measured["lossless"] and measured["median_mbps"] >= minimum,
            "parity_pass": ref["lossless"] and measured["lossless"]
            and measured["median_mbps"] >= 0.99 * ref["median_mbps"],
        }

    improvements = {
        key: 1 - result[key] / baseline[key]
        for key in ("p99_us", "loaded_w", "management_seconds")
    }
    improvement_checks = {
        key: value >= 0.20 - 1e-12 for key, value in improvements.items()
    }
    cases_ok = result["interop_pass"] and result["management_pass"]
    throughput_targets_met = all(item["target_pass"] for item in throughput.values())
    comparison_threshold_met = (
        cases_ok and all(item["parity_pass"] for item in throughput.values())
        and sum(improvement_checks.values()) >= 2
    )
    return {
        "synthetic": data["synthetic"],
        "throughput": throughput,
        "candidate_interop_pass": result["interop_pass"],
        "candidate_management_pass": result["management_pass"],
        "latency_p50_us": {key: value["p50_us"] for key, value in (
            ("reference", baseline), ("candidate", result)
        )},
        "idle_w": {key: value["idle_w"] for key, value in (
            ("reference", baseline), ("candidate", result)
        )},
        "improvement_fraction": improvements,
        "improvement_pass": improvement_checks,
        "throughput_targets_met": throughput_targets_met,
        "comparison_threshold_met": comparison_threshold_met,
        "targets_met": throughput_targets_met and comparison_threshold_met,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("results", type=Path)
    args = parser.parse_args()
    try:
        report = evaluate(json.loads(args.results.read_text(encoding="utf-8")))
    except (OSError, KeyError, OverflowError, TypeError, ValueError) as error:
        parser.exit(2, f"Invalid results: {error}\n")
    print(json.dumps(report, indent=2))
    return 0 if report["targets_met"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
