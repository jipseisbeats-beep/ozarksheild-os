# Architecture
VirtualBox -> Debian 12 Live -> XFCE desktop -> Firefox ESR
-> http://127.0.0.1:8080 -> Flask dashboard.

systemd starts `ozarkshield.service`. The Flask app reads local host metrics
through psutil, network interface state, a local JSONL event file, and optional
Suricata EVE JSON alerts. It does not transmit telemetry.

Trust boundaries:
- Dashboard listens on loopback only.
- Suricata events are read-only inputs.
- nftables policy is supplied as a template and is not activated automatically.
- No remote administration, exploitation, credential collection, or telemetry upload.
