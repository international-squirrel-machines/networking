# Ethernet hubs

**Scaffold. Targets are unverified.** Explore a four-port 10BASE-T half-duplex repeater for legacy interoperability and lab use. The ports share one collision domain and aggregate bandwidth. Choose a verified legacy repeater reference before claiming comparative results. The managed Cisco switch baseline applies to the switch project.

- Throughput: target the 10 Mb/s shared-medium line rate with one sender, and report frame goodput and collision recovery with two senders.
- Latency and power: target p99 port-to-port repeat delay under 5 µs, measured from the first input bit to the first output bit, and under 3 W at the wall with all ports active.
- Interoperability: pass link, bidirectional frame exchange, and collision recovery on every port with two independent 10BASE-T implementations.
- Management: no network management service is planned. Target identifying a disconnected port or sustained collision activity from documented LEDs in under 30 seconds.

See [Ethernet hub validation](validation.md) for the measurement procedure, offline checker, and synthetic examples.
