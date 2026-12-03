# ISM Networking

Standalone network infrastructure for the ISM hardware line.

- [Routers](routers/README.md) forward IP traffic between networks.
- [Switches](switches/README.md) connect Ethernet devices and segment LANs.
- [Hubs](hubs/README.md) cover shared-media Ethernet repeaters for legacy and lab use.
- The existing network card is a host adapter with its own design and firmware. [Network-card README in the ISM hardware repository](https://github.com/squirelworks/international-squirrel-machines/blob/main/network-card/README.md)

Every target here is unverified. For a Cisco comparison, use the same port count and speeds, firmware-era feature set, enabled services, traffic pattern, packet sizes, cables, link partners, and wall-power conditions. Record SKUs, firmware, settings, and raw results. Measure lossless throughput, p50/p99 forwarding latency at the same offered load, idle and loaded wall power, interoperability pass rate, and time to complete management tasks. Repeat each performance run at least three times.

For a defined workload, call ISM ahead only if it delivers at least 99% of the reference’s lossless throughput, passes every required interoperability and management case, and improves at least two of p99 latency, loaded wall power, and median management task time by 20% or more. A router throughput target above a published reference is a separate goal. Confirm it on the same bench before making a comparison claim.
