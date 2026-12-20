#!/usr/bin/env bash
# Fetch the exact upstream jars this port is built from into
# downloads/terralith-tectonic/ and verify their SHA-256.
#
# The jar is not part of this repository. Tectonic is MIT-licensed and its
# converted data is committed under assets/tectonic_reworked/; the jar is only
# needed to regenerate those packs. Terralith is not handled here: it is under
# the Stardust Labs License, which forbids redistributing modified versions,
# and its tooling lives in the private Awin-G/horizon-terralith repository.
set -euo pipefail
here="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
root="$(cd -- "$here/.." && pwd)"
dest="${TT_DOWNLOADS_DIR:-$root/downloads/terralith-tectonic}"
mkdir -p "$dest"

fetch() {
  local name="$1" url="$2" sha256="$3"
  local out="$dest/$name"
  if [ -f "$out" ] && printf '%s  %s\n' "$sha256" "$out" | sha256sum -c --status; then
    echo "ok       $name"
    return
  fi
  echo "fetching $name"
  curl -fsSL --retry 5 --retry-all-errors --connect-timeout 20 -A 'horizon-terralith-tectonic/1.0' \
    -o "$out.part" "$url"
  printf '%s  %s\n' "$sha256" "$out.part" | sha256sum -c --status || {
    echo "checksum mismatch for $name" >&2
    rm -f "$out.part"
    exit 1
  }
  mv -f "$out.part" "$out"
  echo "verified $name"
}

# Pinned Modrinth file versions, 2026-12-19.
fetch 'tectonic-3.0.32-fabric-26.3.jar' \
  'https://cdn.modrinth.com/data/lWDHr9jE/versions/tRBGDcCT/tectonic-3.0.32-fabric-26.3.jar' \
  'c8347238ea204f2815ed401af8290c03b39d5975da8ae2c10f3fdf5461a59f74'

echo "upstream jars ready in $dest"
