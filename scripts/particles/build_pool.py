#!/usr/bin/env python3
"""Collect candidate sentences for the modal-particle exercise into data/private/particle_pool.jsonl.

Sources: Tatoeba Dutch sentences (with or without an English translation), the Common Voice user-submitted
sentences (CC0, no translation) and, if data/private/npo_corpus.jsonl exists (scripts/npo/), Flikken subtitle
lines tagged particle:* without q: flags (src "npo:<MID>:<cue>", dialect "nl-tv", plus the previous line as `context`). Flemish-tagged and proverb/idiom/quote-tagged Tatoeba sentences are dropped.

One record per (sentence, particle). Clear non-particle uses of "maar" (conjunction after a comma / at the start) and of
"hoor" (the verb) are skipped to save labeling time; everything else is left for the labeler to judge.
"""
import json
import re
import sys
from collections import defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import build_vocab as bv  # noqa: E402

PARTICLES = ["even", "eens", "maar", "toch", "wel", "nou", "hoor", "gewoon", "eigenlijk", "hè"]
TOKEN = re.compile(r"[\wèéëï']+")
SUBJECT = {"ik", "je", "jij", "u", "we", "wij", "jullie", "ze", "zij", "hij", "men", "het"}
OUT = bv.PRIV / "particle_pool.jsonl"
NPO_CORPUS = bv.PRIV / "npo_corpus.jsonl"


def candidate(particle, text, toks):
    """toks: list of (token, start, end). Return True if this occurrence is worth labeling."""
    k = next((i for i, t in enumerate(toks) if t[0] == particle), None)
    if k is None:
        return False
    words = [t[0] for t in toks]
    before = text[: toks[k][1]].rstrip()
    if particle == "maar":
        return k > 0 and not before.endswith((",", ";", ":", "-", "—", "–"))
    if particle == "hoor":
        prev = words[k - 1] if k else ""
        nxt = words[k + 1] if k + 1 < len(words) else ""
        return prev not in SUBJECT and nxt not in SUBJECT
    if particle == "even":
        return "als" not in words
    return True


def main():
    nld, links, eng, _ = bv.load_tatoeba()  # fills bv.TAGS
    records, seen = [], set()

    def add(src, sid, text, translation, dialect, context=None):
        toks = [(m.group().lower(), m.start(), m.end()) for m in TOKEN.finditer(text)]
        if not 4 <= len(toks) <= 14 or text[-1] not in ".?!":
            return
        key = text.lower()
        if key in seen:
            return
        words = {t[0] for t in toks}
        for particle in PARTICLES:
            if particle in words and candidate(particle, text, toks):
                seen.add(key)
                records.append({"id": f"{src}:{sid}:{particle}", "particle": particle, "text": text,
                                "translation": translation, "src": f"{src}:{sid}", "dialect": dialect,
                                "tagged_modal": "modal particle" in bv.TAGS.get(sid, ()) if src == "tatoeba" else False,
                                **({"context": context} if context else {})})

    for sid, text in nld.items():
        tags = bv.TAGS.get(sid, set())
        if tags & bv.EXAMPLE_EXCLUDE_TAGS or "dutch - belgium" in tags:
            continue
        tr = next((eng[b] for b in links.get(sid, []) if b in eng), None)
        add("tatoeba", sid, text, tr, "nl" if "dutch - netherlands" in tags else "untagged")

    cv = bv.RAW / "cv_sentence_collector.txt"
    if cv.exists():
        for n, line in enumerate(cv.read_text(encoding="utf-8").splitlines(), 1):
            if line.strip():
                add("cv", n, line.strip(), None, "untagged")

    if NPO_CORPUS.exists():
        npo = {r["id"]: r for r in map(json.loads, NPO_CORPUS.read_text(encoding="utf-8").splitlines())}
        for r in npo.values():
            if any(t.startswith("particle:") for t in r["tags"]) and not any(t.startswith("q:") for t in r["tags"]):
                prev = npo.get(r["prev"])
                add("npo", r["id"][len("npo:"):], r["text"], None, "nl-tv", prev["text"] if prev else None)

    OUT.write_text("\n".join(json.dumps(r, ensure_ascii=False) for r in records) + "\n", encoding="utf-8")
    by = defaultdict(lambda: [0, 0, 0])
    for r in records:
        c = by[r["particle"]]
        c[0] += 1
        c[1] += r["translation"] is not None
        c[2] += r["tagged_modal"]
    print(f"{len(records)} candidate (sentence, particle) records -> {OUT}")
    print(f"{'particle':10}{'records':>8}{'with EN':>9}{'tagged':>8}")
    for p in PARTICLES:
        print(f"{p:10}{by[p][0]:>8}{by[p][1]:>9}{by[p][2]:>8}")


if __name__ == "__main__":
    main()
