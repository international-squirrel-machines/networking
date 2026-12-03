# Evaluate static router forwarding tables offline

Enter interface names with address/prefix lists and static routes with a destination prefix, interface name, and directly reachable next-hop address. The tool selects the longest matching connected or static route for IPv4 or IPv6. It rejects duplicate prefixes, off-link next hops, and the router’s own interface addresses. For IPv4, the most specific matching interface prefix determines whether a next hop is a reserved network or broadcast address. Both addresses of a /31 may be endpoints, so the other endpoint remains eligible. It returns a null route for a valid lookup with no match. Route recursion, ECMP, and policy routing are outside this model.

Run with Python 3.10 or later. The example uses a synthetic configuration.

```sh
python networking/routers/static_routes.py networking/routers/static_routes-example.json 192.0.2.40
```

The output is JSON. Invalid arguments or configurations exit 2. This host tool makes no network requests and does not configure hardware.
