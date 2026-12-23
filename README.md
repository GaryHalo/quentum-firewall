# Gary Halonen's Free Quentum Firewall

Prototype Linux packet-screening, timing-jitter (`The Time Trick`), and `Stage 2 Zone Relay` ruleset designed to isolate public **Survival Knowledge Torrent** (`port 51413`) traffic from local network zones.

## Included in This Release (`main`)
- `firewall/free_firewall.py`: State One packet screening, time-trick jitter pacing, and Stage 2 Zone Relay routing.
- `firewall/cli.py`: Command-line runner for the Free Quentum Firewall (`--tier free`).
- `nftables/gary_halonen_firewall.conf`: Sample `nftables` rate-limit and `debian-transmission` private-subnet isolation rules.

## Notes
- This is an experimental prototype; validate `nftables` rules carefully on a non-production or test interface before live activation.
- The $10.00 Gary Halonen Extreme Quantum Firewall (2-qubit Bell State / `Entang` mirror verification) is maintained separately on the `extreme-tier` branch.

![Halonen's Quantum Firewall Counter Install](assets/quantum-counter-install.jpg)

![Halonen's Quantum Firewall Counter Install](assets/quantum-counter-install.jpg)
