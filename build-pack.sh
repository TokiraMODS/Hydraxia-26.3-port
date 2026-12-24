#!/usr/bin/env bash
# Build a Terra-ready pack zip.
# Terra requires pack.yml at the ROOT of the zip, so we zip the pack contents
# from inside the directory (not the directory itself), excluding .git.
set -euo pipefail

cd "$(dirname "$0")"

OUT="Hydraxia-26.3.zip"

rm -f "$OUT"
# Zip contents at root; exclude git internals and the output file itself.
zip -r "$OUT" . -x ".git/*" -x "$OUT"

echo "Built $OUT"
echo "Verify pack.yml is at the zip root:"
unzip -l "$OUT" | grep -E "pack\.yml$"
