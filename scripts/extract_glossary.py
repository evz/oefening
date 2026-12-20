#!/usr/bin/env python3
"""Extract the Woordenlijst (glossary) from the book PDFs into data/private/glossary.csv.

The output keeps the book's English translation for LOCAL review only; it is never published.

usage: extract_glossary.py BOOK_DIR [OUT_CSV]
  BOOK_DIR holds p298.pdf .. p314.pdf (printed pages 295-311)
"""
import csv
import re
import sys
from collections import Counter
from pathlib import Path

import pdfplumber

FIRST, LAST = 298, 314
NUM = re.compile(r"^\d+,?$")
ARTICLES = {"de", "het"}
SKIP_ROW = ("Deze download", "BIJLAGEN", "WOORDENLIJST", "[Eric", "boomportaal")


def tier_of(fontname: str) -> int:
    if fontname.endswith("-500") or "700" in fontname:
        return 1  # bold: most frequent
    if "Italic" in fontname:
        return 2  # italic: in the top 5000
    return 3  # plain


def page_rows(page, min_top):
    words = page.extract_words(extra_attrs=["fontname", "size"])
    words = [w for w in words if min_top <= w["top"] < 600 and abs(w["size"] - 8.5) < 0.3]
    rows = {}
    for w in words:
        key = next((k for k in rows if abs(k - w["top"]) < 3), w["top"])
        rows.setdefault(key, []).append(w)
    out = []
    for k in sorted(rows):
        text = " ".join(w["text"] for w in sorted(rows[k], key=lambda w: w["x0"]))
        if any(s in text for s in SKIP_ROW):
            continue
        out.append(sorted(rows[k], key=lambda w: w["x0"]))
    return out


def column_anchors(rows):
    """x0 of left headword, left translation, right headword, right translation."""
    c = Counter(round(w["x0"]) for r in rows for w in r)
    # words that start a row are the most common x0s
    firsts = Counter(round(w["x0"]) for r in rows for w in r[:1])
    cand = [x for x, n in c.most_common(12) if n >= 15 or firsts[x] >= 8]
    cand = sorted(set(cand))
    # merge x0s within 3pt
    merged = []
    for x in cand:
        if merged and x - merged[-1] <= 3:
            continue
        merged.append(x)
    if len(merged) < 4:
        raise RuntimeError(f"could not find 4 column anchors: {merged}")
    # choose the 4 with the most first-words/ends; keep the leftmost 4 above margin
    best = sorted(sorted(merged, key=lambda x: -c[x])[:4])
    return best


def join_hyphen(parts):
    out = []
    for p in parts:
        if out and out[-1].endswith("-") and len(out[-1]) > 1 and p[:1].islower():
            out[-1] = out[-1][:-1] + p
        else:
            out.append(p)
    return out


def parse_page(page, min_top, entries):
    rows = page_rows(page, min_top)
    if not rows:
        return
    hl, tl, hr, tr = column_anchors(rows)
    bounds = [(hl, tl, tl, hr), (hr, tr, tr, 9999)]
    for h_lo, h_hi, t_lo, t_hi in bounds:
        cur = None
        for r in rows:
            hw = [w for w in r if h_lo - 3 <= w["x0"] < h_hi - 3]
            tw = [w for w in r if t_lo - 3 <= w["x0"] < t_hi - 3]
            if not hw and not tw:
                continue
            starts_new = bool(hw) and hw[0]["x0"] <= h_lo + 3
            if hw and not starts_new and cur is not None and cur["has_num"]:
                starts_new = True  # indented sub-entry such as "'s avonds"
            if starts_new or cur is None:
                cur = {"hw": [], "tr": [], "font": None, "has_num": False}
                entries.append(cur)
            if hw:
                for w in hw:
                    cur["hw"].append(w["text"])
                    if NUM.match(w["text"]):
                        cur["has_num"] = True
                if cur["font"] is None:
                    first = hw[0]
                    # tier from the headword's own font (skip article if present)
                    pick = hw[1] if first["text"] in ARTICLES and len(hw) > 1 else first
                    cur["font"] = pick["fontname"]
            for w in tw:
                cur["tr"].append(w["text"])


def finalize(e):
    hw = join_hyphen(e["hw"])
    while hw and NUM.match(hw[-1]):
        hw.pop()
    hw = [t for t in hw if not NUM.match(t)]
    article = ""
    if hw and hw[0] in ARTICLES:
        article = hw[0]
        hw = hw[1:]
    nl = " ".join(hw).strip()
    tr = [t for t in join_hyphen(e["tr"]) if not NUM.match(t)]
    en = " ".join(tr).strip()
    flags = []
    if not en:
        flags.append("no-translation")
    if "-" in hw and any(t == "-" for t in hw):
        flags.append("dash")
    if ":" in nl:
        flags.append("odd")
    words = nl.split()
    body = words[1:] if words and words[0] == "zich" else words
    body = [w for w in body if not (w.startswith("(") or w.endswith(")"))]  # optional prepositions like "(op)"
    is_phrase = len(body) > 1 or "dash" in flags
    if re.search(r", \(?zich\)?$", nl):
        flags.append("dup-reflexive")  # "herinneren, zich" duplicates "zich herinneren"
    return {
        "nl": nl,
        "article": article,
        "tier": tier_of(e["font"] or ""),
        "is_phrase": int(is_phrase),
        "reflexive": int(bool(words) and words[0] == "zich"),
        "book_en": en,
        "flags": ",".join(flags),
    }


def main():
    book = Path(sys.argv[1])
    out = Path(sys.argv[2] if len(sys.argv) > 2 else "data/private/glossary.csv")
    raw = []
    seen = set()  # each PDF is a two-page spread that repeats the previous file's last page
    for n in range(FIRST, LAST + 1):
        with pdfplumber.open(book / f"p{n:03d}.pdf") as pdf:
            for i, page in enumerate(pdf.pages):
                if n == LAST and i > 0:
                    continue  # map page
                min_top = 270 if (n == FIRST and i == 0) else 0
                sig = " ".join(w["text"] for w in page.extract_words()[:200])
                if sig in seen:
                    continue
                seen.add(sig)
                parse_page(page, min_top, raw)
    rows = [finalize(e) for e in raw]
    rows = [r for r in rows if r["nl"]]
    out.parent.mkdir(parents=True, exist_ok=True)
    with out.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)
    flagged = [r for r in rows if r["flags"]]
    print(f"{len(rows)} entries -> {out}")
    print("tiers:", dict(Counter(r["tier"] for r in rows)))
    print(f"phrases: {sum(r['is_phrase'] for r in rows)}, reflexive: {sum(r['reflexive'] for r in rows)}")
    print(f"flagged: {len(flagged)}")
    for r in flagged[:40]:
        print("  ", r["flags"], "|", r["article"], r["nl"], "|", r["book_en"])


if __name__ == "__main__":
    main()
