#!/usr/bin/env python3
"""One-off: merge hoor.protest_correct into hoor.assert_reassure (decision after review)."""
import csv
import sys
from collections import Counter
from pathlib import Path

import yaml

sys.path.insert(0, str(Path(__file__).parent))
from apply_review_4 import D, restratify  # noqa: E402


def main():
    inv = yaml.safe_load((D / "inventory.yaml").read_text(encoding="utf-8"))
    fns = inv["hoor"]["functions"]
    inv["hoor"]["functions"] = [f for f in fns if f["id"] != "hoor.protest_correct"]
    for f in inv["hoor"]["functions"]:
        if f["id"] == "hoor.assert_reassure":
            f["label"] = "Friendly assertion / reassurance / pushing back"
            f["description"] = (
                "Default for warm assertions, offers, reassurances (including negative ones: 'niet nodig hoor', 'geeft niet hoor'), "
                "announcements and admiration ('Nou, jij durft hoor!'). Also covers gently defending oneself or correcting a mistaken "
                "assumption or accusation ('Het is niet mijn schuld, hoor', 'Het regent niet hoor'). "
                "Final 'hoor' has one core meaning: take note, I mean it personally.")
            f["cues"] = ("sentence-final hoor, often after a comma: offers, reassurance, mild emphatic statements, announcements; "
                         "self-defence or correction of an assumption or accusation")
            f["why_unsure"] = "Merged from assert_reassure + protest_correct after review (too few protest examples to keep separate)."
    (D / "inventory.yaml").write_text(yaml.safe_dump(inv, allow_unicode=True, sort_keys=False, width=120), encoding="utf-8")
    valid = {f["id"] for p in inv.values() for f in p["functions"]}

    rows = list(csv.DictReader((D / "gold.csv").open(encoding="utf-8-sig")))
    n = 0
    for r in rows:
        if r["function"] == "hoor.protest_correct":
            r["function"] = "hoor.assert_reassure"
            r["quality_note"] = (r["quality_note"] + "; " if r["quality_note"] else "") + "was hoor.protest_correct before the merge"
            n += 1
        assert r["function"] in valid
    restratify(rows)
    with (D / "gold.csv").open("w", newline="", encoding="utf-8-sig") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)
    print(f"merged {n} gold rows; {sum(len(p['functions']) for p in inv.values())} functions left | split {dict(Counter(r['split'] for r in rows))}")


if __name__ == "__main__":
    main()
