#!/usr/bin/env bash
set -euo pipefail
for c in lb debootstrap xorriso mksquashfs; do
 command -v "$c" >/dev/null || { echo "Missing dependency: $c"; exit 1; }
done
echo "Build host checks passed."
