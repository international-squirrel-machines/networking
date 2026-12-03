"""Evaluate port-based VLAN admission and broadcast egress offline."""

import argparse
import json
from pathlib import Path


def vlan_id(value):
    if type(value) is not int or not 1 <= value <= 4094:
        raise ValueError("VLAN ID must be an integer from 1 to 4094")
    return value


def evaluate(config, query):
    if len(query) not in (1, 2):
        raise ValueError("supply an ingress port and optionally a VLAN tag")
    ingress = query[0]
    tag = vlan_id(int(query[1])) if len(query) == 2 else None
    ports = {}
    for name, port in config["ports"].items():
        if not name or port["mode"] not in ("access", "trunk"):
            raise ValueError("each port needs a name and access or trunk mode")
        if port["mode"] == "access":
            native = vlan_id(port["vlan"])
            allowed = {native}
        else:
            if not isinstance(port["vlans"], list) or not port["vlans"]:
                raise ValueError("trunks require an allowed VLAN list")
            allowed = {vlan_id(value) for value in port["vlans"]}
            native = port.get("native_vlan")
            if native is not None and vlan_id(native) not in allowed:
                raise ValueError(f"native VLAN on {name} must be allowed")
        ports[name] = (port["mode"], native, allowed)

    mode, native, allowed = ports[ingress]
    vlan = native if tag is None else tag
    if vlan not in allowed or (mode == "access" and tag is not None):
        return {"ingress": ingress, "admitted": False, "egress": []}
    return {
        "ingress": ingress,
        "admitted": True,
        "vlan": vlan,
        "egress": [
            {"port": name, "tagged": vlan != untagged}
            for name, (_, untagged, membership) in sorted(ports.items())
            if name != ingress and vlan in membership
        ],
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("configuration", type=Path)
    parser.add_argument("query", nargs="+")
    args = parser.parse_args()
    try:
        config = json.loads(args.configuration.read_text(encoding="utf-8"))
        result = evaluate(config, args.query)
    except (AttributeError, OSError, ValueError, TypeError, KeyError) as error:
        parser.exit(2, f"Invalid input: {error}\n")
    print(json.dumps(result, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
