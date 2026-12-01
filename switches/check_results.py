#!/usr/bin/env python3
"""Evaluate a matched pair of managed-switch benchmarks without network access."""

import argparse
import json
import math
from pathlib import Path
from statistics import median

INTEROP = ("vlan_tagged", "vlan_untagged", "rstp_recovery", "lacp_failover", "lldp")
MANAGEMENT = ("vlan_setup", "port_counters", "config_export_restore", "signed_upgrade_rollback")


def samples(record, name):
    values = record[name]
    if not isinstance(values, list) or len(values) < 3 or any(
        type(value) not in (int, float) or not math.isfinite(value) or value <= 0
        for value in values
    ):
        raise ValueError(f"{name} needs at least three positive finite readings")
    return values


def evaluate(data):
    reference, candidate = (data[name] for name in ("reference", "candidate"))
    for record in (reference, candidate):
        if not isinstance(record["model"], str) or not record["model"].strip():
            raise ValueError("model must identify the device")
        if not isinstance(record["firmware"], str) or not record["firmware"].strip():
            raise ValueError("firmware must identify the tested version")
        if not isinstance(record["profile"], str) or not record["profile"].strip():
            raise ValueError("profile must identify the test configuration")
    if reference["profile"] != candidate["profile"]:
        raise ValueError("reference and candidate must use the same test profile")
    if type(data["synthetic"]) is not bool:
        raise ValueError("synthetic must be a boolean")

    def forwarding(record):
        rates = record["rx_mpps_by_ingress"]
        losses = record["loss_frames"]
        if not isinstance(rates, list) or len(rates) < 3 or any(
            not isinstance(trial, list) or len(trial) != 8 or any(
                type(rate) not in (int, float) or not math.isfinite(rate)
                or not 0 <= rate <= 1.49 for rate in trial
            ) for trial in rates
        ):
            raise ValueError("rx_mpps_by_ingress needs three or more eight-port trials")
        if not isinstance(losses, list) or len(losses) != len(rates) or any(
            type(loss) is not int or loss < 0 for loss in losses
        ):
            raise ValueError("loss_frames needs one nonnegative integer per trial")
        return rates, not any(losses)

    reference_rates, reference_lossless = forwarding(reference)
    candidate_rates, candidate_lossless = forwarding(candidate)
    reference_total = median(sum(trial) for trial in reference_rates)
    candidate_total = median(sum(trial) for trial in candidate_rates)
    # 64-byte frames plus 8 bytes of preamble/SFD and 12 bytes of inter-frame gap.
    line_mpps = 1000 / ((64 + 8 + 12) * 8)
    throughput_ok = (
        reference_lossless and candidate_lossless
        and min(rate for trial in candidate_rates for rate in trial) >= 0.99 * line_mpps
        and candidate_total >= 0.99 * reference_total
    )

    for record in (reference, candidate):
        samples(record, "idle_w")
        for group, cases in (("interop", INTEROP), ("management", MANAGEMENT)):
            for case in cases:
                if type(record[group][case]) is not bool:
                    raise ValueError(f"{group}.{case} must be a boolean")

    # Hardware interoperability is exercised against both peers for every case.
    for record in (reference, candidate):
        if type(record["independent_peer_pass"]) is not bool:
            raise ValueError("independent_peer_pass must be a boolean")

    def management_time(record):
        return median(
            sum(trial)
            for trial in zip(*(samples(record["task_seconds"], case) for case in MANAGEMENT),
                             strict=True)
        )

    improvements = {
        key: 1 - median(samples(candidate, key)) / median(samples(reference, key))
        for key in ("p99_us", "loaded_w")
    }
    improvements["management_time"] = 1 - management_time(candidate) / management_time(reference)
    cases_ok = (all(candidate["interop"][case] for case in INTEROP)
                and all(candidate["management"][case] for case in MANAGEMENT)
                and candidate["independent_peer_pass"])
    return {
        "synthetic": data["synthetic"],
        "reference_mpps": reference_total,
        "candidate_mpps": candidate_total,
        "throughput_pass": throughput_ok,
        "required_cases_pass": cases_ok,
        "improvement_fraction": improvements,
        "targets_met": throughput_ok and cases_ok
        and sum(value >= 0.20 - 1e-12 for value in improvements.values()) >= 2,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("results", type=Path)
    args = parser.parse_args()
    try:
        report = evaluate(json.loads(args.results.read_text(encoding="utf-8")))
    except (OSError, KeyError, TypeError, ValueError) as error:
        parser.exit(2, f"Invalid results: {error}\n")
    print(json.dumps(report, indent=2))
    return 0 if report["targets_met"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
