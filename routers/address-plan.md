# Offline router address-plan check

Use this preflight check before assigning LAN addresses. Give each subnet an intended routing domain, segment name, canonical CIDR prefix, and gateway. A dual-stack segment uses two records with the same domain and name. Overlapping prefixes are reported within the same domain and address family. Isolated domains can reuse prefixes.

Gateways must be inside their subnet. IPv4 network and broadcast addresses are rejected for subnet lengths below /31. This tool checks an address plan and does not query, provision, or change a router.

Run the synthetic example with Python 3.10 or later.

```sh
python networking/routers/address_plan.py networking/routers/address-plan-example.json
```

Exit code 0 means no overlaps were found. Exit code 1 reports overlapping segment pairs. Exit code 2 indicates a malformed plan or invalid gateway.
