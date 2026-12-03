"""Offline next-hop eligibility regressions for the router model."""

import unittest

from static_routes import evaluate


class NextHopEligibilityTests(unittest.TestCase):
    def lookup(self, interfaces, next_hop, *, ipv6=False):
        prefix = "::/0" if ipv6 else "0.0.0.0/0"
        destination = "2001:db8:2::5" if ipv6 else "198.51.100.42"
        return evaluate({
            "interfaces": interfaces,
            "routes": [{"prefix": prefix, "interface": "wan", "next_hop": next_hop}],
        }, [destination])["route"]["next_hop"]

    def test_rejects_local_interface_addresses(self):
        for interfaces, address, ipv6 in (
            ({"wan": ["192.0.2.1/24", "192.0.2.2/24"]}, "192.0.2.2", False),
            ({"wan": ["192.0.2.1/24"], "loopback": ["192.0.2.2/32"]}, "192.0.2.2", False),
            ({"wan": ["2001:db8:1::1/64"]}, "2001:db8:1::1", True),
        ):
            with self.subTest(address=address, interfaces=interfaces):
                with self.assertRaisesRegex(ValueError, "local interface address"):
                    self.lookup(interfaces, address, ipv6=ipv6)

    def test_rejects_ipv4_network_and_broadcast_addresses(self):
        for address in ("192.0.2.0", "192.0.2.255"):
            with self.subTest(address=address):
                with self.assertRaisesRegex(ValueError, "network or broadcast"):
                    self.lookup({"wan": ["192.0.2.1/24"]}, address)

    def test_accepts_both_ipv4_point_to_point_peer_positions(self):
        for interface, peer in (("192.0.2.0/31", "192.0.2.1"), ("192.0.2.1/31", "192.0.2.0")):
            with self.subTest(interface=interface):
                self.assertEqual(self.lookup({"wan": [interface]}, peer), peer)

    def test_uses_most_specific_link_for_reserved_addresses(self):
        interfaces = {"wan": ["192.0.2.3/24", "192.0.2.1/31"]}
        self.assertEqual(self.lookup(interfaces, "192.0.2.0"), "192.0.2.0")

    def test_rejects_off_link_next_hop(self):
        with self.assertRaisesRegex(ValueError, "must be on-link"):
            self.lookup({"wan": ["192.0.2.1/24"]}, "203.0.113.1")

    def test_accepts_ipv6_peer(self):
        self.assertEqual(
            self.lookup({"wan": ["2001:db8:1::1/64"]}, "2001:db8:1::2", ipv6=True),
            "2001:db8:1::2",
        )
