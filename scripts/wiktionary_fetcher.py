"""Fetch Wiktionary (en) data via MediaWiki API when kaikki dump is unavailable."""
from __future__ import annotations

import fcntl
import json
import re
import subprocess
import time
import urllib.parse
from pathlib import Path

LOCK_PATH = Path(__file__).resolve().parent / "data" / ".wiktionary.lock"

API = "https://en.wiktionary.org/w/api.php"


class _ApiLock:
    def __enter__(self):
        LOCK_PATH.parent.mkdir(parents=True, exist_ok=True)
        self._fh = open(LOCK_PATH, "w")
        fcntl.flock(self._fh, fcntl.LOCK_EX)
        return self

    def __exit__(self, *_) -> None:
        fcntl.flock(self._fh, fcntl.LOCK_UN)
        self._fh.close()


def _api(params: dict, retries: int = 8) -> dict:
    params = {**params, "format": "json"}
    url = API + "?" + urllib.parse.urlencode(params)
    last_err: Exception | None = None
    for attempt in range(retries):
        with _ApiLock():
            proc = subprocess.run(
                ["curl", "-sS", "-A", "QUAcademic-build/1.0", "-w", "\n%{http_code}", url],
                capture_output=True,
                text=True,
            )
            time.sleep(3.0)
        body, _, code = proc.stdout.rpartition("\n")
        code = code.strip()
        if code == "429":
            wait = 60 + attempt * 30
            print(f"  rate limited, waiting {wait}s …", flush=True)
            time.sleep(wait)
            last_err = RuntimeError("HTTP 429")
            continue
        if proc.returncode != 0 or code not in {"200", ""}:
            last_err = RuntimeError(proc.stderr or f"HTTP {code}")
            time.sleep(2 + attempt)
            continue
        try:
            return json.loads(body)
        except json.JSONDecodeError as exc:
            last_err = exc
            time.sleep(1 + attempt)
    raise RuntimeError(f"Wiktionary API failed after {retries} tries: {last_err}")


POS_HEADER = {
    "noun": r"==\s*Noun\s*==",
    "verb": r"==\s*Verb\s*==",
    "adjective": r"==\s*Adjective\s*==",
}
T_RU = re.compile(r"\{\{t\+?\|ru\|([^}|#]+)")
IPA_EN = re.compile(r"\{\{IPA\|en\|/?([^}/|]+)/?\}\}")
ENPR = re.compile(r"\{\{enPR\|([^}|]+)")
UX_EN = re.compile(r"\{\{ux\|en\|([^}|{]+)")
USEX_EN = re.compile(r"\{\{usex\|en\|([^}|{]+)")
QUOTE_PASSAGE = re.compile(r"passage=([^|}{]{12,220})")
STRESS = str.maketrans("áéíóúàèìòùâêîôûäëïöüý", "аеиоуаеиоуаеиоуаеиоуы")


def fetch_wikitexts(words: list[str]) -> dict[str, str]:
    if len(words) == 1:
        batch_iter = [words]
    else:
        batch_iter = [words[i : i + 10] for i in range(0, len(words), 10)]
    out: dict[str, str] = {}

    def fetch_batch(batch: list[str]) -> dict[str, str]:
        data = _api(
            {
                "action": "query",
                "prop": "revisions",
                "rvprop": "content",
                "titles": "|".join(batch),
            }
        )
        pages = data.get("query", {}).get("pages", {})
        chunk: dict[str, str] = {}
        for page in pages.values():
            title = page.get("title", "")
            revs = page.get("revisions") or []
            if not revs:
                continue
            chunk[title.lower()] = revs[0].get("*", "")
        return chunk

    for batch in batch_iter:
        try:
            out.update(fetch_batch(batch))
        except RuntimeError:
            for word in batch:
                try:
                    out.update(fetch_batch([word]))
                except RuntimeError:
                    continue
        time.sleep(0.35)
    return out


def section_for_pos(wikitext: str, pos: str) -> str:
    pattern = POS_HEADER[pos]
    matches = list(re.finditer(pattern, wikitext, re.I))
    if not matches:
        return wikitext
    start = matches[0].start()
    next_hdr = re.search(r"\n==[^=]", wikitext[start + 1 :])
    end = start + 1 + next_hdr.start() if next_hdr else len(wikitext)
    return wikitext[start:end]


def extract_russian(section: str) -> list[str]:
    seen: set[str] = set()
    out: list[str] = []
    trans = re.search(r"===\s*Translations\s*===", section, re.I)
    chunk = section[trans.start() :] if trans else section
    for raw in T_RU.findall(chunk):
        word = raw.strip().translate(STRESS)
        word = re.sub(r"\s+", " ", word)
        key = word.lower()
        if word and key not in seen:
            seen.add(key)
            out.append(word)
    return out


def extract_ipa(wikitext: str, section: str) -> str:
    for text in (section, wikitext):
        m = IPA_EN.search(text) or ENPR.search(text)
        if m:
            ipa = m.group(1).strip()
            if not ipa.startswith("/"):
                ipa = f"/{ipa}/"
            return ipa
    return ""


def extract_example(section: str, english: str) -> str:
    for pat in (UX_EN, USEX_EN, QUOTE_PASSAGE):
        m = pat.search(section)
        if m:
            return m.group(1).strip()
    for line in section.splitlines():
        if line.strip().startswith("#:") and english.lower() in line.lower():
            m = UX_EN.search(line)
            if m:
                return m.group(1).strip()
    return ""


def wikitext_to_kaikki_entry(word: str, pos: str, wikitext: str) -> dict | None:
    section = section_for_pos(wikitext, pos)
    translations = extract_russian(section)
    if len(translations) < 2:
        translations = extract_russian(wikitext)
    example = extract_example(section, word)
    ipa = extract_ipa(wikitext, section)
    sounds = [{"ipa": ipa.strip("/"), "tags": ["US"]}] if ipa else []
    senses = []
    if example:
        senses.append({"examples": [{"text": example, "tags": ["US"]}]})
    entry = {
        "word": word,
        "lang": "English",
        "lang_code": "en",
        "pos": pos,
        "translations": [{"lang": "Russian", "code": "ru", "word": t} for t in translations],
        "senses": senses,
        "sounds": sounds,
    }
    return entry


class WiktionaryCache:
    def __init__(self, path: Path) -> None:
        self.path = path
        self._entries: dict[tuple[str, str], list[dict]] = {}
        self._fetched_headwords: set[str] = set()
        if path.exists():
            for line in path.read_text(encoding="utf-8").splitlines():
                if not line.strip():
                    continue
                entry = json.loads(line)
                word = (entry.get("word") or "").lower()
                pos = entry.get("pos") or ""
                if word and pos:
                    self._entries.setdefault((word, pos), []).append(entry)
                    self._fetched_headwords.add(word)

    def lookup(self, english: str, pos: str) -> list[dict]:
        return self._entries.get((english.lower(), pos), [])

    def add(self, entry: dict) -> None:
        word = (entry.get("word") or "").lower()
        pos = entry.get("pos") or ""
        self._entries.setdefault((word, pos), []).append(entry)
        with self.path.open("a", encoding="utf-8") as fh:
            fh.write(json.dumps(entry, ensure_ascii=False) + "\n")

    def ensure_headword(self, english: str) -> None:
        key = english.lower()
        if key in self._fetched_headwords:
            return
        self._fetched_headwords.add(key)
        try:
            wikitext = fetch_wikitexts([english]).get(key, "")
        except RuntimeError:
            time.sleep(1)
            try:
                wikitext = fetch_wikitexts([english]).get(key, "")
            except RuntimeError:
                return
        if not wikitext:
            return
        for pos in ("noun", "verb", "adjective"):
            if self._entries.get((key, pos)):
                continue
            entry = wikitext_to_kaikki_entry(english, pos, wikitext)
            if entry and entry.get("translations"):
                self.add(entry)

    def prefetch(self, words: list[str], batch_size: int = 10) -> None:
        todo = [w for w in words if w.lower() not in self._fetched_headwords]
        if not todo:
            return
        print(f"Prefetching {len(todo)} headwords from Wiktionary …")
        for i in range(0, len(todo), batch_size):
            batch = todo[i : i + batch_size]
            try:
                texts = fetch_wikitexts(batch)
            except RuntimeError:
                texts = {}
                for word in batch:
                    try:
                        texts.update(fetch_wikitexts([word]))
                    except RuntimeError:
                        continue
            for word in batch:
                self._fetched_headwords.add(word.lower())
                wikitext = texts.get(word.lower(), "")
                if not wikitext:
                    continue
                for pos in ("noun", "verb", "adjective"):
                    if self._entries.get((word.lower(), pos)):
                        continue
                    entry = wikitext_to_kaikki_entry(word, pos, wikitext)
                    if entry and entry.get("translations"):
                        self.add(entry)
            if (i // batch_size) % 10 == 0:
                print(f"  … {min(i + batch_size, len(todo))}/{len(todo)}", flush=True)
