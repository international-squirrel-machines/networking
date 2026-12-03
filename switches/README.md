# Switches

**Scaffold. Targets are unverified.** Start with an eight-port, non-PoE, managed Gigabit desktop switch.

Cisco lists eight Gigabit copper ports, 16 Gbps switching capacity and 11.90 million packets per second with 64-byte frames for the Catalyst C1200-8T-D. Match this port configuration and line-rate forwarding, then compete on latency, power, and management. [Cisco Catalyst 1200 Series data sheet](https://www.cisco.com/c/en/us/products/collateral/switches/catalyst-1200-series-switches/nb-06-cat1200-ser-data-sheet-cte-en.html)

- Throughput: target nonblocking bidirectional forwarding across eight ports with no loss under non-oversubscribed traffic, including 64-byte frames. Report per-port rate and aggregate forwarding separately from nominal switching capacity.
- Latency and power: target 20% lower p99 latency at matched load and 20% lower loaded wall power. Record idle power with all links up.
- Interoperability: pass tagged and untagged VLAN traffic, RSTP loop recovery, LACP failover, and LLDP neighbor discovery with Cisco and independent peers.
- Management: pass VLAN setup, port counters, configuration export and restore, and signed upgrade and rollback. Target 20% lower median task time from factory defaults.

See the [validation plan](validation.md) and [synthetic result fixture](example-results.json) for the offline benchmark check.

See the [offline VLAN forwarding tool](vlan_forwarding.md).
