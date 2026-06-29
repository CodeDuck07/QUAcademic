"""Parse kaikki.org (Wiktextract) English JSONL for Russian translations, IPA, examples."""
from __future__ import annotations

import gzip
import json
import re
from pathlib import Path
from typing import Iterator

CYRILLIC = re.compile(r"[а-яА-ЯёЁ]")
LATIN_ONLY = re.compile(r"^[A-Za-z0-9][A-Za-z0-9\s\-\.]*$")
BRITISH_SPELLINGS = re.compile(
    r"\b(colour|favour|honour|behaviour|neighbour|centre|metre|litre|theatre|"
    r"organise|organised|organising|realise|realised|analyse|analysed|"
    r"defence|offence|licence|practise|travelled|travelling|cancelled|"
    r"labelled|modelling|fuelling|jewellery|pyjamas|grey|mould|plough|"
    r"programme|catalogue|dialogue|monologue|cheque|sceptical|storey|"
    r"whilst|amongst)\b",
    re.I,
)

POS_MAP = {
    "noun": "noun",
    "verb": "verb",
    "adj": "adjective",
    "adjective": "adjective",
}

OXFORD_POS = {
    "noun": "noun",
    "verb": "verb",
    "adjective": "adjective",
}


def normalize_pos(pos: str) -> str | None:
    return POS_MAP.get((pos or "").strip().lower())


def is_russian_translation(tr: dict) -> bool:
    code = (tr.get("code") or "").lower()
    lang = (tr.get("lang") or "").lower()
    return code == "ru" or lang == "russian" or lang == "русский"


def clean_translation(text: str) -> str:
    text = re.sub(r"\{[^}]+\}", "", text or "")
    text = re.sub(r"\[[^\]]+\]", "", text)
    text = re.sub(r"\([^)]*\)", "", text)
    text = re.sub(r"\s+", " ", text).strip(" ,;—-")
    return text


def split_translations(text: str) -> list[str]:
    parts = re.split(r"[;,/]|(?:\s+или\s+)", text)
    out: list[str] = []
    for part in parts:
        cleaned = clean_translation(part)
        if cleaned:
            out.append(cleaned)
    return out


def has_cyrillic(text: str) -> bool:
    return bool(CYRILLIC.search(text or ""))


def is_anglicism(english: str, translation: str) -> bool:
    t = translation.strip()
    if not has_cyrillic(t):
        return True
    if t.lower() == english.lower():
        return True
    if LATIN_ONLY.fullmatch(t):
        return True
    return False


def is_us_example(text: str) -> bool:
    if not text or len(text) < 8:
        return False
    if BRITISH_SPELLINGS.search(text):
        return False
    return True


def format_ipa(ipa: str) -> str:
    ipa = ipa.strip()
    if not ipa:
        return ""
    if not ipa.startswith("/"):
        ipa = f"/{ipa}/"
    return ipa


def iter_kaikki_entries(path: Path) -> Iterator[dict]:
    opener = gzip.open if path.suffix == ".gz" or path.name.endswith(".jsonl.gz") else open
    with opener(path, "rt", encoding="utf-8") as fh:
        for line in fh:
            line = line.strip()
            if not line:
                continue
            try:
                yield json.loads(line)
            except json.JSONDecodeError:
                continue


class KaikkiIndex:
    """Index kaikki entries by (english word, part of speech)."""

    def __init__(self) -> None:
        self._entries: dict[tuple[str, str], list[dict]] = {}

    def add(self, entry: dict) -> None:
        if (entry.get("lang_code") or "").lower() not in ("en", ""):
            if (entry.get("lang") or "").lower() != "english":
                return
        word = (entry.get("word") or "").strip().lower()
        pos = normalize_pos(entry.get("pos") or "")
        if not word or not pos:
            return
        self._entries.setdefault((word, pos), []).append(entry)

    @classmethod
    def build(cls, path: Path, wanted: set[tuple[str, str]] | None = None) -> "KaikkiIndex":
        index = cls()
        wanted_norm: set[tuple[str, str]] | None = None
        if wanted is not None:
            wanted_norm = {(w.lower(), p) for w, p in wanted}
        for entry in iter_kaikki_entries(path):
            word = (entry.get("word") or "").strip().lower()
            pos = normalize_pos(entry.get("pos") or "")
            if not word or not pos:
                continue
            if wanted_norm is not None and (word, pos) not in wanted_norm:
                continue
            index.add(entry)
        return index

    def lookup(self, english: str, pos: str) -> list[dict]:
        return self._entries.get((english.lower(), pos), [])


def collect_russian_translations(entries: list[dict]) -> list[str]:
    seen: set[str] = set()
    out: list[str] = []

    def add_raw(raw: str | None) -> None:
        if not raw:
            return
        for piece in split_translations(raw):
            key = piece.lower()
            if key not in seen:
                seen.add(key)
                out.append(piece)

    for entry in entries:
        for tr in entry.get("translations") or []:
            if is_russian_translation(tr):
                add_raw(tr.get("word") or tr.get("roman"))
        for sense in entry.get("senses") or []:
            if sense.get("form_of"):
                continue
            for tr in sense.get("translations") or []:
                if is_russian_translation(tr):
                    add_raw(tr.get("word") or tr.get("roman"))
    return out


def extract_ipa(entries: list[dict]) -> str:
    candidates: list[tuple[int, str]] = []
    for entry in entries:
        for sound in entry.get("sounds") or []:
            ipa = sound.get("ipa")
            if not ipa:
                continue
            tags = {str(t).lower() for t in (sound.get("tags") or [])}
            score = 0
            if "us" in tags or "american" in tags or "general-american" in tags:
                score += 3
            if "uk" in tags or "british" in tags or "received-pronunciation" in tags:
                score -= 2
            candidates.append((score, ipa))
    if not candidates:
        return ""
    candidates.sort(key=lambda x: (-x[0], len(x[1])))
    return format_ipa(candidates[0][1])


def extract_example(entries: list[dict], english: str) -> str:
    scored: list[tuple[int, str]] = []
    for entry in entries:
        for sense in entry.get("senses") or []:
            for ex in sense.get("examples") or []:
                text = (ex.get("text") or "").strip()
                if not is_us_example(text):
                    continue
                score = 0
                tags = {str(t).lower() for t in (ex.get("tags") or [])}
                if "us" in tags or "american" in tags:
                    score += 2
                if english.lower() in text.lower():
                    score += 1
                if "tatoeba" in (ex.get("ref") or "").lower():
                    score += 1
                if 20 <= len(text) <= 140:
                    score += 1
                scored.append((score, text))
    if not scored:
        return ""
    scored.sort(key=lambda x: (-x[0], len(x[1])))
    return scored[0][1]


def build_word_record(
    english: str,
    pos: str,
    entries: list[dict],
    *,
    is_it: bool,
) -> dict | None:
    translations = collect_russian_translations(entries)
    translations = [t for t in translations if not is_anglicism(english, t)]
    translations = translations[:5]
    if len(translations) < 1:
        return None

    example = extract_example(entries, english)
    if not example:
        return None

    phonetic = extract_ipa(entries)
    if not phonetic:
        phonetic = f"/{english.lower()}/"

    return {
        "english": english,
        "partOfSpeech": pos,
        "translations": translations,
        "example": example,
        "phonetic": phonetic,
        "isIT": is_it,
        "source": "wiktionary",
    }
