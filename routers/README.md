# Routers

**Scaffold. Targets are unverified.** Start with a compact, four-port Gigabit small-branch router supporting IPv4/IPv6 routing, VLANs, stateful filtering, and site-to-site IPsec.

Cisco's C8200L-1N-4T is a documented reference for this workload. Cisco lists four Gigabit ports and autonomous-mode performance of up to 3.8 Gbps IPv4 forwarding at 1,400 bytes, up to 500 Mbps IPsec at 1,400 bytes, and 400 Mbps IPsec with its 352-byte-average IMIX. Cisco flags a lifecycle notice for the series, so recheck the replacement model before making a purchasing or market comparison. [Cisco Catalyst 8200 Series data sheet](https://www.cisco.com/c/en/us/products/collateral/routers/catalyst-8200-series-edge-platforms/nb-06-cat8200-series-edge-plat-ds-cte-en.html)

- Throughput: target 3.8 Gbps aggregate IPv4 forwarding across four ports and at least 600 Mbps IPsec at 1,400 bytes and 480 Mbps IPsec on the matched IMIX profile. Record aggregation, cipher, enabled features and packet mix.
- Latency and power: target 20% lower p99 latency at matched offered traffic and 20% less loaded wall power. Record idle power separately.
- Interoperability: pass IPv4/IPv6 forwarding, VLAN tagging, and IKEv2/IPsec tunnel setup and rekey against one Cisco peer and one independent implementation.
- Management: pass local provisioning, route inspection, configuration export and restore, and signed upgrade and rollback. Target 20% lower median task time with the same operators and starting state.

See the [validation plan and synthetic examples](validation.md) for the offline benchmark check.

See the [offline static route lookup tool](static_routes.md).
