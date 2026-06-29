#!/bin/bash
# Build words.json from local Wiktionary cache (offline).
set -euo pipefail
cd "$(dirname "$0")/.."
python3 scripts/build_vocabulary.py
