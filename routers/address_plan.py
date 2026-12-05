"""Validate a proposed LAN address plan before configuring routers."""

import argparse
from collections import defaultdict
from ipaddress import ip_address, ip_network
import json
from pathlib import Path

MAX_PLAN_BYTES = 1024 * 1024
MAX_SEGMENTS = 2048
MAX_CONFLICTS = 100


def required_label(record, key):
    value = record[key]
    if not isinstance(value, str) or not value or value != value.strip():
        raise ValueError(f"{key} must be nonempty text without surrounding whitespace")
    return value


def validate(plan):
    entries = plan["segments"]
    if not isinstance(entries, list) or not entries:
        raise ValueError("segments must be a nonempty list")
    if len(entries) > MAX_SEGMENTS:
        raise ValueError(f"plan exceeds {MAX_SEGMENTS} segment records")
    segments = set()
    domains = defaultdict(list)
    conflicts = []
    conflicts_truncated = False
    for entry in entries:
        domain = required_label(entry, "domain")
        name = required_label(entry, "name")
        network = ip_network(required_label(entry, "prefix"))
        gateway = ip_address(required_label(entry, "gateway"))
        key = (domain, name, network.version)
        if key in segments:
            raise ValueError(f"duplicate segment {domain}/{name} for IPv{network.version}")
        segments.add(key)
        if gateway.version != network.version or gateway not in network:
            raise ValueError(f"gateway {gateway} is outside {network}")
        if network.version == 4 and network.prefixlen < 31 and gateway in (
            network.network_address, network.broadcast_address
        ):
            raise ValueError(f"gateway {gateway} is a reserved endpoint of {network}")

        peers = domains[domain, network.version]
        for other_name, other_network in (() if conflicts_truncated else peers):
            if network.overlaps(other_network):
                if len(conflicts) == MAX_CONFLICTS:
                    conflicts_truncated = True
                    break
                conflicts.append({
                    "domain": domain,
                    "first": {"segment": other_name, "prefix": str(other_network)},
                    "second": {"segment": name, "prefix": str(network)},
                })
        peers.append((name, network))
    report = {"segments": len(entries), "conflicts": conflicts, "valid": not conflicts}
    if conflicts_truncated:
        report["conflicts_truncated"] = True
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("plan", type=Path)
    args = parser.parse_args()
    try:
        with args.plan.open("rb") as source:
            payload = source.read(MAX_PLAN_BYTES + 1)
        if len(payload) > MAX_PLAN_BYTES:
            raise ValueError(f"plan exceeds {MAX_PLAN_BYTES} bytes")
        report = validate(json.loads(payload.decode("utf-8")))
    except (OSError, ValueError, TypeError, KeyError, RecursionError) as error:
        parser.exit(2, f"Invalid plan: {error}\n")
    print(json.dumps(report, indent=2))
    return 0 if report["valid"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
