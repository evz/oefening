#!/usr/bin/env python3
"""One-off: apply the second bulk review (content/particles/bulk_review_sample_2_reviewed.csv) to gold.csv.

Same rules as apply_review_7: reviewed rows join gold with the reviewer's label; rows rejected (REPLACE) or flagged
ungrammatical / unnatural / Belgian are left out; the model's note is dropped where the label changed or the note was flagged.
"""
import csv
import re
import sys
from collections import Counter
from pathlib import Path

import yaml

sys.path.insert(0, str(Path(__file__).parent))
from apply_review_4 import D, restratify  # noqa: E402

BAD = {"ungrammatical", "unnatural", "belgian"}


def parse(c):
    c = c.strip()
    flags = re.findall(r"FLAG \(([^)]+)\)", c)
    reject = c.upper().startswith("REPLACE")
    ch = re.search(r"CHANGE\s*->\s*([\w\.è]+)", c)
    kp = re.search(r"KEEP\s*\(([\w\.è]+)\)", c)
    return reject, flags, (ch.group(1) if ch else None), (kp.group(1) if kp else None)


def main():
    inv = yaml.safe_load((D / "inventory.yaml").read_text(encoding="utf-8"))
    valid = {f["id"] for p in inv.values() for f in p["functions"]}
    gold = list(csv.DictReader((D / "gold.csv").open(encoding="utf-8-sig")))
    have = {r["id"] for r in gold}
    stats = Counter()
    for r in csv.DictReader((D / "bulk_review_sample_2_reviewed.csv").open(encoding="utf-8-sig")):
        reject, flags, changed_to, kept = parse(r["reviewer_correction"])
        if reject:
            stats["rejected (REPLACE)"] += 1
            continue
        if set(flags) & BAD:
            stats["left out (ungrammatical / unnatural / Belgian)"] += 1
            continue
        fn = changed_to or kept or r["function"]
        assert fn in valid, (r["id"], fn)
        assert r["id"] not in have, r["id"]
        label_changed = fn != r["function"]
        note = "" if (label_changed or "note" in flags) else r["model_note"]
        quality = "; ".join(f"{f}: {r['reviewer_correction'][:140]}" for f in flags if f in ("translation", "note"))
        gold.append({"id": r["id"], "particle": r["particle"], "sentence": r["sentence"], "translation": "" if "translation" in flags else r["translation"],
                     "function": fn, "note": note, "confidence": "medium" if "ambiguous" in flags else "high",
                     "why_unsure": r["reviewer_correction"][:200] if "ambiguous" in flags else "", "split": "", "source": r["source"],
                     "review": "changed" if label_changed else "confirmed", "quality_note": quality,
                     "reviewer_correction": r["reviewer_correction"]})
        stats["added to gold" + (" (label changed)" if label_changed else "")] += 1
    restratify(gold)
    with (D / "gold.csv").open("w", newline="", encoding="utf-8-sig") as f:
        w = csv.DictWriter(f, fieldnames=list(gold[0].keys()))
        w.writeheader()
        w.writerows(gold)
    print(dict(stats))
    print(f"gold: {len(gold)} rows | split {dict(Counter(r['split'] for r in gold))} | review {dict(Counter(r['review'] for r in gold))}")
    n = Counter(r["function"] for r in gold)
    print("functions with no test row:", sorted(f for f in valid if not f.endswith('.other') and not any(r['split']=='test' and r['function']==f for r in gold)))
    print("functions with fewer than 4 gold rows:", {f: n[f] for f in valid if not f.endswith('.other') and n[f] < 4})


if __name__ == "__main__":
    main()
