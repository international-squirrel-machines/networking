# Router validation plan

The fixtures are synthetic. This procedure and checker do not establish router performance or a Cisco comparison result.

1. Record both models and firmware versions. Use one profile ID for the same four-port Gigabit configuration, enabled services, routing, cable and peer setup, and offered-load definition. Record the configuration and raw data separately. The checker compares profile IDs, so the operator must confirm that the setups match.
2. Measure aggregate received rate in Mbit/s without double-counting ingress and egress. Run at least three equal-duration trials with loss counters for each workload. For IPv4 forwarding and IPsec, use 1,400-byte packets in their respective runs. For IPsec IMIX, record the packet-size distribution and use the same mix on both devices. Use the 352-byte average from the [router baseline](README.md) when reproducing that profile. Keep cipher, tunnel count, direction and aggregation consistent.
3. Use a predefined workload and the same offered load to record per-trial p50 and p99 forwarding latency in microseconds and loaded wall power in watts. Record idle wall power separately. Retain at least three readings per metric.
4. With both a Cisco peer and an independent peer, verify IPv4/IPv6 forwarding, VLAN tagging, IKEv2 tunnel establishment and IPsec rekey. Record each result by peer. With the same operators and starting state, verify and time local provisioning, route inspection, configuration export and restore, and signed upgrade and rollback. Enter task timings in the same trial order. The checker compares median total task time.

The report distinguishes the absolute throughput goals (3,800 / 600 / 480 Mbit/s) from the comparison threshold. Each throughput goal requires zero loss in all candidate trials and a median received rate at or above its target. The comparison requires lossless trials on both devices, at least 99% of reference throughput in every workload, passing candidate interoperability and management cases, and at least two 20% improvements across p99 latency, loaded wall power, and management time.

From the repository root, run with Python 3.10 or later:

```sh
python networking/routers/check_results.py networking/routers/synthetic-pass.json
python networking/routers/check_results.py networking/routers/synthetic-fail.json
```

Exit code 0 means both sets of thresholds were met. Exit code 1 means a threshold was missed. Exit code 2 means the input is invalid. The failing fixture intentionally misses the IPsec IMIX target and independent-peer rekey. For real results, replace the fixture values with measurements and set `synthetic` to false.
