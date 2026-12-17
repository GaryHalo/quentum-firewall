import argparse
from firewall.free_firewall import FreeQuantumFirewall, Packet


def main():
    parser = argparse.ArgumentParser(description="Halonen's Quantum Firewall CLI")
    parser.add_argument("--tier", choices=["free"], default="free")
    args = parser.parse_args()

    fw = FreeQuantumFirewall()
    pkt = Packet("203.0.113.50", 51413, "TCP", 256, is_torrent_handshake=True)
    print(fw.process(pkt))


if __name__ == "__main__":
    main()
