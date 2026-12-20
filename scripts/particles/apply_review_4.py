#!/usr/bin/env python3
"""One-off: add the reviewed rows from content/particles/gold_missing_reviewed.csv to gold.csv and re-stratify."""
import csv
import hashlib
from collections import Counter, defaultdict
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent.parent
D = ROOT / "content" / "particles"

DROP = {"cv:44163:nou"}  # garbled fragment
CHANGE = {"tatoeba:12799308:wel": dict(function="wel.contrast", confidence="high", why_unsure="",
          note="Explicit 'niet ..., maar ... wel' polarity contrast: but I DO enjoy stories.")}
FIX = {
    "tatoeba:9735266:nou": dict(translation="That's precisely the fun of it.", quality_note="Tatoeba translation ('part of the fun') corrected"),
    "tatoeba:3633283:nou": dict(translation="Just go to bed.", quality_note="Tatoeba translation added 'back'; corrected"),
    "tatoeba:3568682:nou": dict(note="'geef het nou maar' = come on, just give it (to him)."),
    "tatoeba:8402258:wel": dict(sentence="Je vindt dat niet leuk om te doen, of wel?", quality_note="Tatoeba original has a dt-error ('Je vind'); corrected here"),
}
# near-identical templates: keep them in the same split
PIN_TRAIN = {"tatoeba:8228564:hè", "claude:9:hè"}


def restratify(rows):
    by = defaultdict(list)
    for r in rows:
        by[r["function"]].append(r)
    for rs in by.values():
        rs.sort(key=lambda r: (r["id"] in PIN_TRAIN, hashlib.md5(r["id"].encode()).hexdigest()))
        n_test = 0 if len(rs) <= 2 else max(1, round(0.35 * len(rs)))
        for i, r in enumerate(rs):
            r["split"] = "test" if i < n_test else "train"
    return by


def main():
    inv = yaml.safe_load((D / "inventory.yaml").read_text(encoding="utf-8"))
    valid = {f["id"] for p in inv.values() for f in p["functions"]}
    rows = list(csv.DictReader((D / "gold.csv").open(encoding="utf-8-sig")))
    have = {r["id"] for r in rows}
    for r in csv.DictReader((D / "gold_missing_reviewed.csv").open(encoding="utf-8-sig")):
        if r["id"] in DROP or r["id"] in have:
            continue
        status = "changed" if r["id"] in CHANGE else "confirmed"
        row = {"id": r["id"], "particle": r["particle"], "sentence": r["sentence"], "translation": r["translation"], "function": r["function"],
               "note": r["note"], "confidence": r["confidence"], "why_unsure": r["why_unsure"], "split": "", "source": r["source"],
               "review": status, "quality_note": "", "reviewer_correction": r["reviewer_correction"].strip()}
        row.update(CHANGE.get(r["id"], {}))
        row.update(FIX.get(r["id"], {}))
        assert row["function"] in valid
        rows.append(row)
    by = restratify(rows)
    with (D / "gold.csv").open("w", newline="", encoding="utf-8-sig") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)

    # inventory notes from the review
    for p in inv.values():
        for fn in p["functions"]:
            if fn["id"] == "nou.nou_ja" and "hedge" not in fn["description"]:
                fn["description"] += " It can also soften or hedge a disagreement ('Nou ja, dat zou ik niet willen zeggen' = well, I wouldn't say that)."
            if fn["id"] == "wel.would_like" and "not the fixed" not in fn["cues"]:
                fn["cues"] += ("; 'zou wel eens willen weten/zien' is modal wel + the particle eens, not the fixed phrase 'wel eens' "
                               "(ever/sometimes = wel.set_phrase)")
    (D / "inventory.yaml").write_text(yaml.safe_dump(inv, allow_unicode=True, sort_keys=False, width=120), encoding="utf-8")

    print(f"gold: {len(rows)} rows | split {dict(Counter(r['split'] for r in rows))} | review {dict(Counter(r['review'] for r in rows))}")
    print("functions with no test row:", sorted(f for f in valid if not f.endswith('.other') and not any(r['split'] == 'test' for r in by.get(f, []))))
    print("functions with no train row:", sorted(f for f in valid if not f.endswith('.other') and not any(r['split'] == 'train' for r in by.get(f, []))))
    thin = {f: len(by.get(f, [])) for f in valid if not f.endswith('.other') and len(by.get(f, [])) < 4}
    print("functions with fewer than 4 rows:", thin)


if __name__ == "__main__":
    main()
