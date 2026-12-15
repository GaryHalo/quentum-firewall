import unittest
from firewall.free_firewall import FreeQuentumFirewall, Packet
from firewall.extreme_firewall import ExtremeQuantumFirewall


class TestQuentumFirewall(unittest.TestCase):
    def test_free_torrent_and_rate_limit(self):
        fw = FreeQuentumFirewall()
        pkt = Packet("198.51.100.50", 51413, "TCP", 128, is_torrent_handshake=True)
        first = fw.process(pkt)
        self.assertEqual(first["action"], "FORWARDED")
        self.assertEqual(first["tag"], "TAG_SURVIVAL_TORRENT")

        for _ in range(fw.MAX_PUBLIC_PEER_RATE):
            fw.process(Packet("198.51.100.50", 51413, "TCP", 128, is_torrent_handshake=True))

        blocked = fw.process(Packet("198.51.100.50", 51413, "TCP", 128, is_torrent_handshake=True))
        self.assertEqual(blocked["action"], "BLOCKED")
        self.assertEqual(blocked["reason"], "DROP_RATE_LIMIT")

    def test_extreme_valid_and_fallback(self):
        eqf = ExtremeQuantumFirewall(license_key="EXT10-1234-5678-9012")
        pkt = Packet("198.51.100.77", 51413, "TCP", 128, is_torrent_handshake=True)
        phase = eqf.derive_phase("node-01", "nonce-001")

        ok = eqf.process_extreme(pkt, node_id="node-01", client_phase=phase, nonce="nonce-001")
        self.assertTrue(ok["license_valid"])
        self.assertEqual(ok["jitter_ms"], 0.0)
        self.assertEqual(ok["bell_correlation"], 1.0)
        self.assertIn("STAGE_2_PRIORITY_MIRROR_RELAY", ok["route"])

        bad_phase = eqf.process_extreme(pkt, node_id="node-01", client_phase=phase + 0.05, nonce="nonce-001")
        self.assertEqual(bad_phase["bell_correlation"], 0.0)
        self.assertGreater(bad_phase["jitter_ms"], 0.0)
        self.assertIn("RELAY_TO_SANDBOX_SEED_ZONE", bad_phase["route"])

    def test_extreme_invalid_license_and_non_torrent(self):
        eqf = ExtremeQuantumFirewall(license_key="BAD-KEY-0000")
        torrent_pkt = Packet("198.51.100.77", 51413, "TCP", 128, is_torrent_handshake=True)
        phase = eqf.derive_phase("node-01", "nonce-001")

        bad_lic = eqf.process_extreme(torrent_pkt, node_id="node-01", client_phase=phase, nonce="nonce-001")
        self.assertFalse(bad_lic["license_valid"])
        self.assertEqual(bad_lic["bell_correlation"], 0.0)
        self.assertIn("RELAY_TO_SANDBOX_SEED_ZONE", bad_lic["route"])

        valid_eqf = ExtremeQuantumFirewall(license_key="EXT10-1234-5678-9012")
        non_torrent = Packet("198.51.100.88", 80, "TCP", 64, is_torrent_handshake=False)
        res = valid_eqf.process_extreme(non_torrent, node_id="node-01", client_phase=phase, nonce="nonce-001")
        self.assertNotIn("STAGE_2_PRIORITY_MIRROR_RELAY", res["route"])


if __name__ == "__main__":
    unittest.main()
