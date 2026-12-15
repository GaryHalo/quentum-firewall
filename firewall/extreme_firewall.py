import hashlib
import os

try:
    import numpy as np
    import pennylane as qml
    HAS_PENNYLANE = True
except ImportError:
    np = None
    qml = None
    HAS_PENNYLANE = False

from firewall.free_firewall import FreeQuentumFirewall, Packet


class ExtremeQuantumFirewall(FreeQuentumFirewall):
    def __init__(self, shared_mirror_secret: str | None = None):
        super().__init__()
        self.secret = shared_mirror_secret or os.environ.get("EXTREME_MIRROR_SECRET", "CHANGE_ME_LOCAL_SECRET")
        self.qnode = self._build_qnode() if HAS_PENNYLANE else None

    def _build_qnode(self):
        try:
            dev = qml.device("lightning.gpu", wires=2, shots=256)
        except Exception:
            dev = qml.device("default.qubit", wires=2, shots=256)

        @qml.qnode(dev)
        def _circuit(phase_shift: float):
            qml.Hadamard(wires=0)
            qml.CNOT(wires=[0, 1])
            qml.RZ(phase_shift, wires=0)
            qml.RZ(-phase_shift, wires=1)
            return qml.counts(wires=[0, 1])

        return _circuit

    def derive_phase(self, node_id: str, session_nonce: str) -> float:
        digest = hashlib.sha256(f"{self.secret}:{node_id}:{session_nonce}".encode()).hexdigest()
        scale = np.pi if np is not None else 3.141592653589793
        return (int(digest[:8], 16) / 0xFFFFFFFF) * scale

    def verify_mirror(self, node_id: str, client_phase: float, session_nonce: str) -> tuple[bool, float]:
        if not self.qnode:
            return False, 0.0
        expected = self.derive_phase(node_id, session_nonce)
        counts = self.qnode(abs(expected - client_phase))
        total = sum(counts.values()) or 1
        score = (counts.get("00", 0) + counts.get("11", 0)) / total
        return score >= 0.95, round(score, 4)

    def process_extreme(self, pkt: Packet, node_id: str, client_phase: float, nonce: str) -> dict:
        passed, status = self.state_one_screen(pkt)
        if not passed:
            return {"tier": "EXTREME_10", "ip": pkt.src_ip, "action": "BLOCKED", "reason": status}

        verified, score = self.verify_mirror(node_id, client_phase, nonce)
        if verified and status == "TAG_SURVIVAL_TORRENT":
            return {
                "tier": "EXTREME_10",
                "ip": pkt.src_ip,
                "action": "FORWARDED",
                "tag": status,
                "jitter_ms": 0.0,
                "bell_correlation": score,
                "route": f"STAGE_2_PRIORITY_MIRROR_RELAY -> {pkt.src_ip}:{pkt.dst_port} (Unthrottled Sync)",
            }

        delay_ms = self.the_time_trick(status)
        route = self.stage_two_zone_relay(pkt, status)
        return {
            "tier": "EXTREME_10",
            "ip": pkt.src_ip,
            "action": "FORWARDED",
            "tag": status,
            "jitter_ms": delay_ms,
            "bell_correlation": score,
            "route": route,
        }
