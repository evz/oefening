#!/usr/bin/env python3
"""Build public/data/phrases.json.

Sources:
  - Wikivoyage Dutch phrasebook (CC BY-SA), fetched into data/raw/wikivoyage_dutch.json
  - multi-word entries from the book glossary (data/private/phrase_candidates.csv): only the Dutch phrase is
    used; English comes from kaikki.org (Wiktionary) or from scripts/overrides.yaml (`phrases:` section)
"""
import csv
import json
import re
import sys
import urllib.request
from pathlib import Path


sys.path.insert(0, str(Path(__file__).parent))
import build_vocab as bv  # noqa: E402

ROOT = bv.ROOT
OUT = ROOT / "public" / "data" / "phrases.json"
WV = bv.RAW / "wikivoyage_dutch.json"
UA = "oefening-dutch-drill/0.1 (personal learning project)"


def fetch_wikivoyage():
    if WV.exists():
        return
    url = "https://en.wikivoyage.org/w/api.php?action=parse&page=Dutch_phrasebook&prop=wikitext&format=json&formatversion=2"
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    WV.write_bytes(urllib.request.urlopen(req).read())


SKIP_CATEGORIES = {
    "Pronunciation guide", "Vowels", "Short vowels", "Long vowels", "Diphthongs", "Consonants",
    "Numbers", "Days", "Months", "Colours", "Time", "Writing time",
}


COLON = "\ue000"  # stands in for <nowiki>:</nowiki> while the line is split at its real separator


def clean(s):
    s = re.sub(r"\[\[(?:[^|\]]*\|)?([^\]]*)\]\]", r"\1", s)  # wiki links
    s = re.sub(r"\(''.*?''\)|\(''[^()]*\)''", "", s)  # (''pronunciation''), also with nested or misplaced markup
    s = re.sub(r"</?abbr[^>]*>", "", s)  # keep the text, drop the hover explanation
    s = s.replace(COLON, ":")
    s = s.replace("'''", "").replace("''", "")
    return re.sub(r"\s+", " ", s).strip().rstrip(":").strip()


def split_alternatives(dutch):
    """'Hoe heet je? , or Wat is jouw naam?' -> [..]; returns (note, [phrases])."""
    note = None
    m = re.match(r"\((formal|informal|polite|familiar)[^)]*\)\s*", dutch)
    if m:
        note = m.group(1)
        dutch = dutch[m.end():]
    parts = [p.strip(" ,") for p in re.split(r",?\s+or\s+", dutch)]
    return note, [p for p in parts if p]


def parse_wikivoyage():
    text = json.loads(WV.read_text())["parse"]["wikitext"]
    items, category, last_en, last_note = [], "General", None, None
    for raw in text.splitlines():
        raw = raw.replace("<nowiki>:</nowiki>", COLON)
        h = re.match(r"^=+\s*(.+?)\s*=+\s*$", raw)
        if h:
            category = clean(h.group(1))
            continue
        if raw.startswith(";"):
            body = raw[1:].strip()
            if ":" not in body:
                continue
            en_raw, nl_raw = body.split(":", 1)
            en_raw = clean(en_raw)
            last_en = en_raw
        elif raw.startswith(":") and last_en:
            en_raw, nl_raw = last_en, raw[1:]
        else:
            continue
        nl_raw = clean(nl_raw)
        if nl_raw.startswith("{Flanders}"):
            continue  # the Dutch variant of the same phrase is kept
        nl_raw = nl_raw.replace("{Netherlands}", "").strip()
        note_en = None
        m = re.search(r"\(([^)]*)\)\s*$", en_raw)
        if m and not re.search(r"\d", m.group(1)):  # "(2:15)" belongs to the phrase, not a note
            note_en = m.group(1)
            en_raw = en_raw[: m.start()].strip()
        if "_" in nl_raw or "_" in en_raw or not nl_raw or not en_raw:
            continue
        if category in SKIP_CATEGORIES:
            continue
        note, alts = split_alternatives(nl_raw)
        for nl in alts:
            # keep real phrases: at least two words, and not a fragment like "...English books."
            if len(nl.split()) < 2 or nl.startswith(("...", "…")):
                continue
            n = note or note_en
            item = {"nl": nl, "en": [en_raw], "category": category}
            if n:
                item["note"] = n
            items.append(item)
    return items


def expand_dash(nl):
    """'plan, van - zijn' -> 'van plan zijn'"""
    if "," in nl and "-" in nl.split():
        head, rest = nl.split(",", 1)
        return re.sub(r"\s+", " ", rest.replace("-", head.strip())).strip()
    return nl


def main():
    fetch_wikivoyage()
    ov = bv.load_overrides()
    ov_ph = ov.get("phrases", {}) or {}

    items = parse_wikivoyage()
    wv_count = len(items)

    rows = list(csv.DictReader((bv.PRIV / "phrase_candidates.csv").open(encoding="utf-8")))
    needed = set()
    for r in rows:
        needed.add(expand_dash(r["nl"]).lower())
    kk = bv.load_kaikki(needed)
    unresolved = []
    for r in rows:
        nl = expand_dash(r["nl"])
        if r["flags"] == "dup-reflexive" or any(c in nl for c in "/:,…") or nl in ov.get("skip", []):
            continue  # duplicates of explicit entries, odd layouts, fragments
        en = ov_ph.get(nl)
        if not en:
            cands = kk.get(nl) or kk.get(nl.lower()) or []
            pos_hint = None
            entry, _ = bv.pick_entry(cands, pos_hint, r["book_en"])
            if entry:
                en, _ = bv.choose_glosses(entry, r["book_en"])
        if not en:
            unresolved.append(f"{nl}  (book: {r['book_en']})")
            continue
        items.append({"nl": nl, "en": en, "category": "Course phrases"})

    used, out = set(), []
    for it in items:
        base = "p-" + bv.slug(it["nl"])[:40]
        iid, n = base, 2
        while iid in used:
            iid = f"{base}-{n}"
            n += 1
        used.add(iid)
        out.append({"id": iid, **it})

    OUT.write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    (bv.PRIV / "phrase_unresolved.md").write_text("\n".join(f"- {u}" for u in unresolved) + "\n", encoding="utf-8")
    print(f"wrote {len(out)} phrases ({wv_count} from Wikivoyage, {len(out) - wv_count} from course list) -> {OUT}")
    print(f"unresolved course phrases: {len(unresolved)} (see data/private/phrase_unresolved.md)")


if __name__ == "__main__":
    main()
