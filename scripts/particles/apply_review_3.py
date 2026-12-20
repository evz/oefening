#!/usr/bin/env python3
"""One-off: apply the review of the 53 added rows (content/particles/gold_new_reviewed.csv) to gold.csv."""
import csv
import hashlib
import json
from collections import Counter, defaultdict
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent.parent
D = ROOT / "content" / "particles"

CHANGE = {"tatoeba:9087009:eigenlijk": dict(function="eigenlijk.reveal", confidence="high", why_unsure="",
          note="Discloses the actual fact against an assumption: actually, I don't have a gun (binary, not gradable).")}
DROP = {"tatoeba:399367:eigenlijk"}  # near-duplicate of a test row
FIX = {"tatoeba:10732787:maar": dict(translation="I wish I could do more.",
                                     quality_note="Tatoeba's English translation had the wrong tense; corrected here")}
QUALITY = {"tatoeba:12347747:hoor": "'raakt ... buiten' is Belgian Dutch",
           "tatoeba:3249965:maar": "'maar gewoon' is slightly more idiomatic word order than 'gewoon maar'"}
NEW = [
    ("cv:35315:eigenlijk", "eigenlijk.hedge", "high", "", "Softened admission: I don't really know which is worse."),
    ("cv:3908:eigenlijk", "eigenlijk.hedge", "high", "", "Softened objection: this amendment doesn't really seem necessary."),
    ("tatoeba:11568666:eigenlijk", "eigenlijk.hedge", "high", "", "Softens a refusal: I don't really want to go swimming."),
    ("tatoeba:9752676:eigenlijk", "eigenlijk.reveal", "high", "", "Candid truth: actually, I'm impressed."),
]


def restratify(rows, valid):
    by = defaultdict(list)
    for r in rows:
        by[r["function"]].append(r)
    for rs in by.values():
        rs.sort(key=lambda r: hashlib.md5(r["id"].encode()).hexdigest())
        n_test = 0 if len(rs) <= 2 else max(1, round(0.35 * len(rs)))
        for i, r in enumerate(rs):
            r["split"] = "test" if i < n_test else "train"
    return by


def main():
    pool = {}
    for line in (ROOT / "data/private/particle_pool.jsonl").read_text(encoding="utf-8").splitlines():
        r = json.loads(line)
        pool[r["id"]] = r
    inv = yaml.safe_load((D / "inventory.yaml").read_text(encoding="utf-8"))
    valid = {f["id"] for p in inv.values() for f in p["functions"]}
    reviewed = {r["id"]: r["reviewer_correction"].strip() for r in csv.DictReader((D / "gold_new_reviewed.csv").open(encoding="utf-8-sig"))}
    rows = list(csv.DictReader((D / "gold.csv").open(encoding="utf-8-sig")))
    out = []
    for r in rows:
        if r["id"] in DROP:
            continue
        if r["id"] in reviewed:
            r["review"] = "changed" if r["id"] in CHANGE else "confirmed"
            if reviewed[r["id"]]:
                r["reviewer_correction"] = reviewed[r["id"]]
        r.update(CHANGE.get(r["id"], {}))
        r.update(FIX.get(r["id"], {}))
        if r["id"] in QUALITY:
            r["quality_note"] = QUALITY[r["id"]]
        assert r["function"] in valid
        out.append(r)
    for rid, fn, conf, why, note in NEW:
        b = pool[rid]
        out.append({"id": rid, "particle": b["particle"], "sentence": b["text"], "translation": b["translation"] or "", "function": fn,
                    "note": note, "confidence": conf, "why_unsure": why, "split": "", "source": b["src"],
                    "review": "new (replacement, not yet reviewed)", "quality_note": "", "reviewer_correction": ""})
    by = restratify(out, valid)
    with (D / "gold.csv").open("w", newline="", encoding="utf-8-sig") as f:
        w = csv.DictWriter(f, fieldnames=list(out[0].keys()))
        w.writeheader()
        w.writerows(out)

    # inventory: the reviewer's boundary for eigenlijk.hedge vs reveal
    for p in inv.values():
        for fn in p["functions"]:
            if fn["id"] == "eigenlijk.hedge" and "gradable" not in fn["description"]:
                fn["description"] += (" Hedge fits gradable or quantifiable negatives ('not really any / much'); a binary fact "
                                      "('Ik heb eigenlijk geen pistool') discloses the actual state of affairs and is reveal.")
    (D / "inventory.yaml").write_text(yaml.safe_dump(inv, allow_unicode=True, sort_keys=False, width=120), encoding="utf-8")

    print(f"gold: {len(out)} rows | split {dict(Counter(r['split'] for r in out))} | review {dict(Counter(r['review'] for r in out))}")
    print("functions with no test row:", sorted(f for f in valid if not f.endswith('.other') and not any(r['split'] == 'test' for r in by.get(f, []))))


if __name__ == "__main__":
    main()
