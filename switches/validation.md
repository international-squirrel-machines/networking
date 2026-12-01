# Managed-switch validation plan

This is a benchmark plan and offline check. The example contains synthetic numbers. No switch has been measured for this change.

1. Record both models, firmware versions, and a shared test profile that identifies port mapping, enabled features, traffic, cables, link partners, and power conditions. Use the same eight-port non-PoE Gigabit setup for both devices.
2. For each of at least three equal-duration trials, configure four disjoint port pairs and send 64-byte Ethernet frames in both directions at nominal line rate. Record the received million frames per second attributed to each of the eight ingress ports, in port order, and total missing frames. The checker allows 1% rate tolerance per port, requires zero lost frames on both devices, and compares median aggregate rates separately.
3. For at least three trials, record the p99 forwarding latency in microseconds at the same offered load and wall power in watts at idle with all links up and under matched load. Keep raw measurements and record p50 latency alongside p99. The checker compares median p99 and loaded power and checks that idle readings are present.
4. Exercise tagged and untagged VLAN forwarding, RSTP recovery, LACP failover, and LLDP discovery with a Cisco peer and an independent stack. Record each outcome and preserve traces. A case passes only if it works with both peers. Record whether the independent peer completed every case.
5. From the same starting state and with the same operators, repeat VLAN setup, port-counter inspection, configuration export and restore, and signed upgrade and rollback at least three times. Record functional pass/fail and elapsed seconds for each task. Enter timings in the same trial order across tasks so the checker can compare median total workflow time.

Use [the result fixture](example-results.json) as the input shape. Replace all synthetic values with the measurements and retain the raw evidence alongside the resulting JSON. Set `synthetic` to false only for actual measurements.

From the repository root, run with Python 3.10 or later:

```sh
python networking/switches/check_results.py networking/switches/example-results.json
```

Exit codes are 0 when targets are met, 1 when a target misses, and 2 for invalid input. The decision requires at least 99% of reference lossless throughput, a passing candidate on every required case, and at least two 20% improvements among p99 latency, loaded wall power, and total management time. The checker evaluates supplied data. A passing fixture does not establish a comparative hardware result.
