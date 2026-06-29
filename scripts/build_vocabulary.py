#!/usr/bin/env python3
"""Build words.json from Oxford word lists + local Wiktionary cache.

Sources (scripts/data/):
  - oxford-5k.csv           Oxford 3000/5000 (B1+) word list
  - it_words.json           IT/AI vocabulary
  - wiktionary-cache.jsonl  pre-fetched en.wiktionary.org entries (offline)
"""
from __future__ import annotations

import csv
import json
import random
import subprocess
import sys
from pathlib import Path

random.seed(42)

ROOT = Path(__file__).parent
DATA = ROOT / "data"
OUT = ROOT.parent / "QUAcademic" / "Resources" / "words.json"
REJECTED = ROOT / "rejected_words.json"

OXFORD_CSV = DATA / "oxford-5k.csv"
IT_JSON = DATA / "it_words.json"
WIKTIONARY_CACHE = DATA / "wiktionary-cache.jsonl"

OXFORD_LEVELS = {"b1", "b2", "c1", "c2"}
TARGET_PER_POS = 1000
IT_PER_POS = 200  # ~20% of 3000 when cache is full
LEVEL_ORDER = {"b1": 0, "b2": 1, "c1": 2, "c2": 3}

sys.path.insert(0, str(ROOT))
from kaikki_parser import (  # noqa: E402
    OXFORD_POS,
    build_word_record,
    has_cyrillic,
    is_anglicism,
)
from wiktionary_fetcher import WiktionaryCache  # noqa: E402

BRITISH_SPELLINGS = __import__("kaikki_parser").BRITISH_SPELLINGS


def download_file(url: str, dest: Path) -> None:
    dest.parent.mkdir(parents=True, exist_ok=True)
    if dest.exists():
        return
    print(f"Downloading {url} …")
    subprocess.run(
        ["curl", "-L", "--fail", "-o", str(dest), url],
        check=True,
    )


class CacheIndex:
    def __init__(self, cache: WiktionaryCache) -> None:
        self.cache = cache

    def lookup(self, english: str, pos: str) -> list[dict]:
        return self.cache.lookup(english, pos)


def build_word_index() -> CacheIndex:
    if not WIKTIONARY_CACHE.exists():
        raise FileNotFoundError(f"Missing {WIKTIONARY_CACHE}")
    cache = WiktionaryCache(WIKTIONARY_CACHE)
    pairs = len(cache._entries)
    headwords = len(cache._fetched_headwords)
    print(f"Loaded Wiktionary cache: {pairs} word+pos entries, {headwords} headwords")
    return CacheIndex(cache)


def ensure_data_files() -> None:
    DATA.mkdir(parents=True, exist_ok=True)
    if not OXFORD_CSV.exists():
        download_file(
            "https://raw.githubusercontent.com/nalgeon/words/main/data/oxford-5k.csv",
            OXFORD_CSV,
        )
    if not IT_JSON.exists():
        raise FileNotFoundError(f"Missing {IT_JSON}")
    if not WIKTIONARY_CACHE.exists():
        raise FileNotFoundError(f"Missing {WIKTIONARY_CACHE}")


def load_oxford_candidates() -> dict[str, list[dict]]:
    buckets: dict[str, list[dict]] = {"noun": [], "adjective": [], "verb": []}
    seen: set[tuple[str, str]] = set()
    with OXFORD_CSV.open(encoding="utf-8") as fh:
        for row in csv.DictReader(fh):
            pos = OXFORD_POS.get((row.get("pos") or "").strip().lower())
            level = (row.get("level") or "").strip().lower()
            word = (row.get("word") or "").strip()
            if not pos or not word or level not in OXFORD_LEVELS:
                continue
            key = (word.lower(), pos)
            if key in seen:
                continue
            seen.add(key)
            buckets[pos].append(
                {"english": word, "partOfSpeech": pos, "level": level, "isIT": False}
            )
    for pos in buckets:
        buckets[pos].sort(key=lambda x: (LEVEL_ORDER.get(x["level"], 9), x["english"].lower()))
    return buckets


def load_it_candidates() -> dict[str, list[dict]]:
    buckets: dict[str, list[dict]] = {"noun": [], "adjective": [], "verb": []}
    data = json.loads(IT_JSON.read_text(encoding="utf-8"))
    seen: set[tuple[str, str]] = set()
    for item in data:
        word = (item.get("english") or "").strip()
        pos = item.get("partOfSpeech") or ""
        if not word or pos not in buckets:
            continue
        key = (word.lower(), pos)
        if key in seen:
            continue
        seen.add(key)
        buckets[pos].append({"english": word, "partOfSpeech": pos, "isIT": True})
    random.shuffle(buckets["noun"])
    random.shuffle(buckets["adjective"])
    random.shuffle(buckets["verb"])
    return buckets


def reject(reason: str, english: str, pos: str, is_it: bool, extra: dict | None = None) -> dict:
    row = {
        "english": english,
        "partOfSpeech": pos,
        "isIT": is_it,
        "reason": reason,
    }
    if extra:
        row.update(extra)
    return row


def try_build(
    candidate: dict,
    index: CacheIndex,
    rejected: list[dict],
) -> dict | None:
    english = candidate["english"]
    pos = candidate["partOfSpeech"]
    is_it = candidate.get("isIT", False)
    entries = index.lookup(english, pos)
    if not entries:
        rejected.append(reject("no_wiktionary_entry", english, pos, is_it))
        return None

    record = build_word_record(english, pos, entries, is_it=is_it)
    if record is None:
        translations = []
        for e in entries:
            from kaikki_parser import collect_russian_translations

            translations.extend(collect_russian_translations([e]))
        reason = "no_translation"
        if translations:
            valid = [t for t in translations if not is_anglicism(english, t) and has_cyrillic(t)]
            if not valid:
                reason = "anglicism_or_no_cyrillic"
            elif len(valid) < 2:
                reason = "too_few_translations"
            else:
                reason = "no_example"
        rejected.append(
            reject(reason, english, pos, is_it, {"sampleTranslations": translations[:8]})
        )
        return None

    if BRITISH_SPELLINGS.search(record["example"]):
        rejected.append(reject("british_example", english, pos, is_it))
        return None

    return record


def fill_bucket(
    general: list[dict],
    it: list[dict],
    index: CacheIndex,
    rejected: list[dict],
    *,
    total: int,
    it_count: int,
) -> list[dict]:
    result: list[dict] = []
    used: set[tuple[str, str]] = set()

    def take(pool: list[dict], limit: int) -> None:
        nonlocal result
        for cand in pool:
            if len(result) >= limit:
                return
            key = (cand["english"].lower(), cand["partOfSpeech"])
            if key in used:
                continue
            built = try_build(cand, index, rejected)
            if built:
                used.add(key)
                result.append(built)

    take(it, it_count)
    take(general, total)
    return result[:total]


def prepare_bucket(words: list[dict], total: int, it_target: int) -> list[dict]:
    gen = [w for w in words if not w.get("isIT")]
    it = [w for w in words if w.get("isIT")]
    random.shuffle(gen)
    random.shuffle(it)
    result: list[dict] = []
    gi = ii = 0
    for i in range(total):
        use_it = i % 5 == 4 and ii < len(it)
        if use_it and ii < len(it):
            result.append(it[ii])
            ii += 1
        elif gi < len(gen):
            result.append(gen[gi])
            gi += 1
        elif ii < len(it):
            result.append(it[ii])
            ii += 1
    return result


def first_letter(word: dict) -> str:
    return word["english"][0].lower()


def spread_by_first_letter(words: list[dict]) -> list[dict]:
    if len(words) <= 1:
        return list(words)
    remaining = list(words)
    random.shuffle(remaining)
    result = [remaining.pop(0)]
    while remaining:
        last = first_letter(result[-1])
        pick = next((i for i, w in enumerate(remaining) if first_letter(w) != last), 0)
        result.append(remaining.pop(pick))
    return result


def interleave_day(nouns: list[dict], adjs: list[dict], verbs: list[dict]) -> list[dict]:
    groups = [
        spread_by_first_letter(nouns),
        spread_by_first_letter(adjs),
        spread_by_first_letter(verbs),
    ]
    idx = [0, 0, 0]
    result: list[dict] = []
    last = None
    turn = 0
    while len(result) < 30:
        picked = False
        for offset in range(3):
            gi = (turn + offset) % 3
            if idx[gi] >= len(groups[gi]):
                continue
            word = groups[gi][idx[gi]]
            if last is None or first_letter(word) != last:
                idx[gi] += 1
                result.append(word)
                last = first_letter(word)
                turn = (gi + 1) % 3
                picked = True
                break
        if picked:
            continue
        for gi in range(3):
            if idx[gi] < len(groups[gi]):
                word = groups[gi][idx[gi]]
                idx[gi] += 1
                result.append(word)
                last = first_letter(word)
                turn = (gi + 1) % 3
                break
    return result


def assign_days(nouns: list[dict], adjs: list[dict], verbs: list[dict], days: int) -> list[dict]:
    words: list[dict] = []
    wid = 1
    for day in range(1, days + 1):
        day_nouns = nouns[(day - 1) * 10 : day * 10]
        day_adjs = adjs[(day - 1) * 10 : day * 10]
        day_verbs = verbs[(day - 1) * 10 : day * 10]
        for w in interleave_day(day_nouns, day_adjs, day_verbs):
            entry = dict(w)
            entry["id"] = wid
            entry["dayIndex"] = day
            words.append(entry)
            wid += 1
    return words


PINNED: list[tuple[str, str]] = [("frequency", "noun")]


def pin_words(
    buckets: dict[str, list[dict]],
    index: CacheIndex,
    rejected: list[dict],
) -> None:
    for english, pos in PINNED:
        if any(w["english"].lower() == english and w["partOfSpeech"] == pos for w in buckets[pos]):
            continue
        record = try_build(
            {"english": english, "partOfSpeech": pos, "isIT": False},
            index,
            rejected,
        )
        if not record:
            continue
        rest = [w for w in buckets[pos] if w["english"].lower() != english]
        buckets[pos] = [record] + rest[: max(0, len(rest) - 1)]


def main() -> None:
    ensure_data_files()
    rejected: list[dict] = []

    oxford = load_oxford_candidates()
    it = load_it_candidates()
    index = build_word_index()

    nouns = fill_bucket(oxford["noun"], it["noun"], index, rejected, total=TARGET_PER_POS, it_count=IT_PER_POS)
    adjs = fill_bucket(oxford["adjective"], it["adjective"], index, rejected, total=TARGET_PER_POS, it_count=IT_PER_POS)
    verbs = fill_bucket(oxford["verb"], it["verb"], index, rejected, total=TARGET_PER_POS, it_count=IT_PER_POS)

    pos_buckets = {"noun": nouns, "adjective": adjs, "verb": verbs}
    pin_words(pos_buckets, index, rejected)
    nouns, adjs, verbs = pos_buckets["noun"], pos_buckets["adjective"], pos_buckets["verb"]

    balanced = min(len(nouns), len(adjs), len(verbs))
    if balanced < 30:
        raise RuntimeError(
            f"Not enough words in cache: nouns={len(nouns)}, adjs={len(adjs)}, verbs={len(verbs)}"
        )

    nouns = nouns[:balanced]
    adjs = adjs[:balanced]
    verbs = verbs[:balanced]

    it_target = max(1, balanced // 5)
    nouns = prepare_bucket(nouns, balanced, it_target)
    adjs = prepare_bucket(adjs, balanced, it_target)
    verbs = prepare_bucket(verbs, balanced, it_target)

    days = balanced // 10
    words = assign_days(nouns, adjs, verbs, days)

    for english, pos in PINNED:
        if any(w["english"].lower() == english for w in words):
            continue
        record = try_build(
            {"english": english, "partOfSpeech": pos, "isIT": False},
            index,
            rejected,
        )
        if not record:
            continue
        for i, w in enumerate(words):
            if not w.get("isIT") and w["partOfSpeech"] == pos:
                words[i] = {**record, "id": w["id"], "dayIndex": w["dayIndex"]}
                break

    OUT.parent.mkdir(parents=True, exist_ok=True)
    with OUT.open("w", encoding="utf-8") as fh:
        json.dump(words, fh, ensure_ascii=False, indent=2)

    REJECTED.write_text(json.dumps(rejected, ensure_ascii=False, indent=2), encoding="utf-8")

    it_n = sum(1 for w in words if w["isIT"])
    print(f"OK: {len(words)} words ({days} days), {it_n} IT ({it_n * 100 / len(words):.1f}%)")
    print(f"Per POS in cache: nouns={len(nouns)}, adjs={len(adjs)}, verbs={len(verbs)}")
    print(f"Rejected: {len(rejected)}")
    print(f"Written: {OUT}")
    print(f"Rejected log: {REJECTED}")

    freq = next((w for w in words if w["english"] == "frequency"), None)
    if freq:
        print(f"frequency → {', '.join(freq['translations'])}")


if __name__ == "__main__":
    main()
