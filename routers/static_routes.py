"""Look up an IPv4 or IPv6 destination in a static routing table."""

from ipaddress import ip_address, ip_interface, ip_network
import argparse
import json
from pathlib import Path


def evaluate(config, query):
    if len(query) != 1:
        raise ValueError("supply one destination address")
    destination = ip_address(query[0])
    interfaces = {}
    routes = {}
    local_addresses = set()
    for name, prefixes in config["interfaces"].items():
        if not name or not isinstance(prefixes, list) or not prefixes:
            raise ValueError("each interface needs a name and address list")
        if any(not isinstance(prefix, str) for prefix in prefixes):
            raise ValueError("interface prefixes must be strings")
        addresses = tuple(ip_interface(prefix) for prefix in prefixes)
        local_addresses.update((address.version, int(address.ip)) for address in addresses)
        networks = tuple(address.network for address in addresses)
        interfaces[name] = networks
        for network in set(networks):
            if network in routes:
                raise ValueError(f"connected prefix {network} belongs to multiple interfaces")
            routes[network] = {"interface": name, "next_hop": None}

    for entry in config["routes"]:
        if not isinstance(entry["prefix"], str) or not isinstance(entry["next_hop"], str):
            raise ValueError("route prefix and next hop must be strings")
        network = ip_network(entry["prefix"])
        if network in routes:
            raise ValueError(f"duplicate route for {network}")
        interface = entry["interface"]
        next_hop = ip_address(entry["next_hop"])
        links = (
            link for link in interfaces[interface]
            if next_hop.version == link.version and next_hop in link
        )
        link = max(links, key=lambda prefix: prefix.prefixlen, default=None)
        if next_hop.version != network.version or link is None:
            raise ValueError(f"next hop {next_hop} must be on-link for {interface}")
        if (next_hop.version, int(next_hop)) in local_addresses:
            raise ValueError(f"next hop {next_hop} is a local interface address")
        if (
            link.version == 4 and link.prefixlen < 31
            and next_hop in (link.network_address, link.broadcast_address)
        ):
            raise ValueError(f"next hop {next_hop} is a network or broadcast address on {link}")
        routes[network] = {"interface": interface, "next_hop": str(next_hop)}

    matches = (prefix for prefix in routes if prefix.version == destination.version and destination in prefix)
    best = max(matches, key=lambda prefix: prefix.prefixlen, default=None)
    if best is None:
        return {"destination": str(destination), "route": None}
    return {"destination": str(destination), "route": {"prefix": str(best), **routes[best]}}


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
