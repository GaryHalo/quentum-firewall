import random
import time
from dataclasses import dataclass


@dataclass
class Packet:
    src_ip: str
    dst_port: int
    protocol: str
    payload_size: int
    is_torrent_handshake: bool = False
    malformed: bool = False


class FreeQuantumFirewall:
    TORRENT_PORT = 51413
    MAX_PUBLIC_PEER_RATE = 25

    def __init__(self):
        self.peer_counts: dict[str, int] = {}

    def state_one_screen(self, pkt: Packet) -> tuple[bool, str]:
        if pkt.malformed or pkt.payload_size <= 0:
            return False, "DROP_MALFORMED"
        self.peer_counts[pkt.src_ip] = self.peer_counts.get(pkt.src_ip, 0) + 1
        if self.peer_counts[pkt.src_ip] > self.MAX_PUBLIC_PEER_RATE:
            return False, "DROP_RATE_LIMIT"
        if pkt.dst_port == self.TORRENT_PORT or pkt.is_torrent_handshake:
            return True, "TAG_SURVIVAL_TORRENT"
        return True, "TAG_STANDARD"

    def the_time_trick(self, tag: str) -> float:
        jitter = random.uniform(0.015, 0.065) if tag == "TAG_SURVIVAL_TORRENT" else random.uniform(0.005, 0.030)
        time.sleep(jitter)
        return round(jitter * 1000, 2)

    def stage_two_zone_relay(self, pkt: Packet, tag: str) -> str:
        if tag == "TAG_SURVIVAL_TORRENT":
            return f"RELAY_TO_SANDBOX_SEED_ZONE -> {pkt.src_ip}:{pkt.dst_port} (Read-Only Swarm)"
        return f"RELAY_TO_PROTECTED_ZONE_2 -> {pkt.src_ip}:{pkt.dst_port}"

    def process(self, pkt: Packet) -> dict:
        passed, status = self.state_one_screen(pkt)
        if not passed:
            return {"tier": "FREE", "ip": pkt.src_ip, "action": "BLOCKED", "reason": status}
        delay_ms = self.the_time_trick(status)
        route = self.stage_two_zone_relay(pkt, status)
        return {
            "tier": "FREE",
            "ip": pkt.src_ip,
            "action": "FORWARDED",
            "tag": status,
            "jitter_ms": delay_ms,
            "route": route,
        }
