#!/usr/bin/env python3
"""Prefetch Oxford+IT headwords into scripts/data/wiktionary-cache.jsonl."""
import sys
from pathlib import Path

ROOT = Path(__file__).parent
sys.path.insert(0, str(ROOT))

from build_vocabulary import load_it_candidates, load_oxford_candidates  # noqa: E402
from wiktionary_fetcher import WiktionaryCache  # noqa: E402

def main() -> None:
    wanted = set()
    for bucket in (*load_oxford_candidates().values(), *load_it_candidates().values()):
        for item in bucket:
            wanted.add(item["english"].lower())
    cache = WiktionaryCache(ROOT / "data" / "wiktionary-cache.jsonl")
    cache.prefetch(sorted(wanted), batch_size=5)
    print("Done.")

if __name__ == "__main__":
    main()
