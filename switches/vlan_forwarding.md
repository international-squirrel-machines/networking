# Evaluate switch VLAN admission and egress offline

Enter named access ports with one VLAN and trunks with an allowed VLAN list and optional native VLAN. Access ports accept untagged traffic only. A trunk admits untagged traffic when configured with a native VLAN and admits tags on its allowed list. The result lists broadcast egress ports and their tagging. Link state, MAC learning, and spanning tree are outside this model. Append a VLAN ID after the ingress port to query a tagged frame.

Run with Python 3.10 or later. The example uses a synthetic configuration.

```sh
python networking/switches/vlan_forwarding.py networking/switches/vlan_forwarding-example.json desk
```

The output is JSON. Invalid arguments or configurations exit 2. This host tool makes no network requests and does not configure hardware.
