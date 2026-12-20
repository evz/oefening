#!/usr/bin/env python3
"""Export content/particles/inventory.yaml to content/particles/inventory.csv for review in a spreadsheet.

Fill in `reviewer_correction` (any free text: "merge with X", "wrong: ...", a corrected description) and send it back.
"""
import csv
from pathlib import Path

import yaml

D = Path(__file__).resolve().parent.parent.parent / "content" / "particles"


def main():
    inv = yaml.safe_load((D / "inventory.yaml").read_text(encoding="utf-8"))
    rows = []
    for particle, p in inv.items():
        for fn in p["functions"]:
            rows.append({"particle": particle, "function_id": fn["id"], "kind": fn["kind"], "label": fn["label"],
                         "description": fn["description"], "cues": fn["cues"], "english_rendering": fn["english"],
                         "confidence": fn["confidence"], "why_unsure": fn["why_unsure"],
                         "reviewed": fn.get("reviewed", False), "previous_review_note": fn.get("review_note", ""), "reviewer_correction": ""})
    with (D / "inventory.csv").open("w", newline="", encoding="utf-8-sig") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)
    print(len(rows), "functions ->", D / "inventory.csv")


if __name__ == "__main__":
    main()
