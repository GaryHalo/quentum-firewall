import hashlib
import os
import re

try:
    import numpy as np
    import pennylane as qml
    HAS_PENNYLANE = True
except ImportError:
    np = None
    qml = None
    HAS_PENNYLANE = False

from firewall.free_firewall import FreeQuantumFirewall, Packet

LICENSE_PATTERN = re.compile(r"^EXT10-[A-Z0-9]{4}-[A-Z0-9]{4}-[A-Z0-9]{4}$")


class ExtremeQuantumFirewall(FreeQuantumFirewall):
    def __init__(
        self,
        shared_mirror_secret: str | None = None,
        license_key: str | None = None,
        phase_tolerance: float = 1e-3,
    ):
        super().__init__()
        self.secret = shared_mirror_secret or os.environ.get("EXTREME_MIRROR_SECRET", "CHANGE_ME_LOCAL_SECRET")
        self.license_key = license_key or os.environ.get("EXTREME_LICENSE_KEY", "")
        self.phase_tolerance = phase_tolerance
        self.qnode = self._build_qnode() if HAS_PENNYLANE else None

    @staticmethod
    def validate_license_key(key: str | None) -> bool:
        """Validate the $10.00 Extreme tier license key format (EXT10-XXXX-XXXX-XXXX)."""
        if not key:
            return False
        return bool(LICENSE_PATTERN.match(key.strip()))

    def _build_qnode(self):
        try:
            dev = qml.device("lightning.gpu", wires=2)
        except Exception:
            dev = qml.device("default.qubit", wires=2)

        @qml.set_shots(256)
        @qml.qnode(dev)
        def _circuit(phase_delta: float):
            qml.Hadamard(wires=0)
            qml.CNOT(wires=[0, 1])
            qml.RZ(phase_delta, wires=0)
            qml.RZ(-phase_delta, wires=1)
            return qml.counts(wires=[0, 1])

        return _circuit

    def derive_phase(self, node_id: str, session_nonce: str) -> float:
        digest = hashlib.sha256(f"{self.secret}:{node_id}:{session_nonce}".encode()).hexdigest()
        scale = float(np.pi) if np is not None else 3.141592653589793
        return (int(digest[:8], 16) / 0xFFFFFFFF) * scale

    def verify_mirror(self, node_id: str, client_phase: float, session_nonce: str) -> tuple[bool, float]:
        if not self.qnode:
            return False, 0.0
        expected = self.derive_phase(node_id, session_nonce)
        phase_delta = abs(expected - client_phase)
        if phase_delta > self.phase_tolerance:
            return False, 0.0
        counts = self.qnode(0.0)
        total = sum(counts.values()) or 1
        score = float((counts.get("00", 0) + counts.get("11", 0)) / total)
        return score >= 0.95, round(score, 4)

    def process_extreme(
        self,
        pkt: Packet,
        node_id: str,
        client_phase: float,
        nonce: str,
        license_key: str | None = None,
    ) -> dict:
        passed, status = self.state_one_screen(pkt)
        if not passed:
            return {"tier": "EXTREME_10", "ip": pkt.src_ip, "action": "BLOCKED", "reason": status}

        active_key = license_key if license_key is not None else self.license_key
        license_valid = self.validate_license_key(active_key)

        if license_valid:
            verified, score = self.verify_mirror(node_id, client_phase, nonce)
            if verified and status == "TAG_SURVIVAL_TORRENT":
                return {
                    "tier": "EXTREME_10",
                    "ip": pkt.src_ip,
                    "action": "FORWARDED",
                    "tag": status,
                    "license_valid": True,
                    "jitter_ms": 0.0,
                    "bell_correlation": score,
                    "route": f"STAGE_2_PRIORITY_MIRROR_RELAY -> {pkt.src_ip}:{pkt.dst_port} (Unthrottled Sync)",
                }
        else:
            verified, score = False, 0.0

        delay_ms = self.the_time_trick(status)
        route = self.stage_two_zone_relay(pkt, status)
        return {
            "tier": "EXTREME_10",
            "ip": pkt.src_ip,
            "action": "FORWARDED",
            "tag": status,
            "license_valid": license_valid,
            "jitter_ms": delay_ms,
            "bell_correlation": score,
            "route": route,
        }
