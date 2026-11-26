# OzarkShield OS
Original defensive Linux security appliance for Oracle VirtualBox.

## Features
- Debian 12 live ISO configuration with XFCE desktop
- Local-only Flask dashboard at http://127.0.0.1:8080
- CPU, RAM, disk, uptime and network-interface monitoring
- Local JSONL security event viewer
- Read-only Suricata EVE alert reader
- Optional nftables baseline template (not enabled automatically)

## Build
Build on Debian 12 amd64 with internet access:
```bash
sudo apt update
sudo apt install -y live-build debootstrap xorriso squashfs-tools
cd OzarkShieldOS
sudo ./scripts/build_iso.sh
```
The ISO is copied to `build/ozarkshield-amd64.iso`. Debian packages are fetched
from Debian repositories during the build; no prebuilt third-party distro is used.

## VirtualBox
Create a Debian (64-bit) VM, allocate 4 GB RAM (8 GB recommended), 2 CPUs
(4 recommended), and a 40 GB dynamically allocated VDI. Attach the ISO.
Use NAT for basic testing or Host-only networking for an isolated lab.
This starter release is a live image; persistent installation is not configured.

## Security limitations
The dashboard binds to 127.0.0.1 only. Do not expose it to a LAN without adding
authentication, TLS, CSRF protection, rate limiting and an access policy.
Suricata is installed but needs interface/rule tuning. The firewall template
is not automatically applied. This is a defensive starter system, not a
certified security product. Test only systems you own or are authorized to manage.
