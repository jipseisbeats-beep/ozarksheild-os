#!/usr/bin/env bash
set -euo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT"
if [[ $EUID -ne 0 ]]; then echo "Run: sudo ./scripts/build_iso.sh"; exit 1; fi
./scripts/check_build_host.sh
mkdir -p build
lb clean --purge || true
lb config --mode debian --distribution bookworm --architectures amd64 \
 --archive-areas "main contrib non-free-firmware" --binary-images iso-hybrid \
 --debian-installer false \
 --bootappend-live "boot=live components username=user hostname=ozarkshield"
lb build
ISO="$(find . -maxdepth 2 -type f -name '*.iso' -print -quit)"
if [[ -z "$ISO" ]]; then echo "No ISO found; inspect live-build output."; exit 2; fi
cp "$ISO" build/ozarkshield-amd64.iso
echo "Created $ROOT/build/ozarkshield-amd64.iso"
