#!/usr/bin/env python3
"""Download the open datasets used to build the site into data/raw/ (git-ignored).

- kaikki.org Dutch dictionary (English Wiktionary extract, CC BY-SA)  ~257 MB
- Tatoeba Dutch + English sentences and the nld-eng links (CC BY 2.0 FR) ~28 MB
"""
import bz2
import shutil
import sys
import urllib.request
from pathlib import Path

RAW = Path(__file__).resolve().parent.parent / "data" / "raw"

FILES = {
    "kaikki-dutch.jsonl": "https://kaikki.org/dictionary/Dutch/kaikki.org-dictionary-Dutch.jsonl",
    "nld_sentences.tsv": "https://downloads.tatoeba.org/exports/per_language/nld/nld_sentences.tsv.bz2",
    "eng_sentences.tsv": "https://downloads.tatoeba.org/exports/per_language/eng/eng_sentences.tsv.bz2",
    "nld-eng_links.tsv": "https://downloads.tatoeba.org/exports/per_language/nld/nld-eng_links.tsv.bz2",
    "nld_tags.tsv": "https://downloads.tatoeba.org/exports/per_language/nld/nld_tags.tsv.bz2",
    # Common Voice user-submitted Dutch sentences (CC0), no translations
    "cv_sentence_collector.txt": "https://raw.githubusercontent.com/common-voice/common-voice/main/server/data/nl/sentence-collector.txt",
}


def fetch(name: str, url: str):
    dest = RAW / name
    if dest.exists():
        print(f"have {name}")
        return
    print(f"fetching {name} ...", flush=True)
    tmp = dest.with_suffix(dest.suffix + ".part")
    with urllib.request.urlopen(url) as resp, tmp.open("wb") as out:
        shutil.copyfileobj(resp, out)
    if url.endswith(".bz2"):
        with bz2.open(tmp, "rb") as src, dest.open("wb") as out:
            shutil.copyfileobj(src, out)
        tmp.unlink()
    else:
        tmp.rename(dest)
    print(f"  {dest.stat().st_size / 1e6:.1f} MB")


if __name__ == "__main__":
    RAW.mkdir(parents=True, exist_ok=True)
    for n, u in FILES.items():
        try:
            fetch(n, u)
        except Exception as e:  # noqa: BLE001
            print(f"failed {n}: {e}", file=sys.stderr)
            sys.exit(1)
