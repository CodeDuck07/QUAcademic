#!/bin/bash
# Download kaikki.org English Wiktionary dump (~470 MB gzip).
set -euo pipefail
DIR="$(cd "$(dirname "$0")/data" && pwd)"
URL="https://kaikki.org/dictionary/English/kaikki.org-dictionary-English.jsonl.gz"
EXPECTED=492557567
PART="$DIR/kaikki-english.jsonl.gz.part"
OUT="$DIR/kaikki-english.jsonl.gz"

mkdir -p "$DIR"
echo "Downloading to $PART"
curl -L --fail --retry 20 --retry-delay 10 -C - -o "$PART" "$URL"

SIZE=$(stat -f%z "$PART" 2>/dev/null || stat -c%s "$PART")
if [ "$SIZE" -lt $((EXPECTED * 95 / 100)) ]; then
  echo "ERROR: incomplete download ($SIZE bytes, expected ~$EXPECTED). Retry this script."
  exit 1
fi

mv -f "$PART" "$OUT"
ls -lh "$OUT"
echo "OK: $(stat -f%z "$OUT" 2>/dev/null || stat -c%s "$OUT") bytes"
