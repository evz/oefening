#!/usr/bin/env python3
"""One-off: 'wel eens' (= ever / sometimes) is taught under eens, not under wel.

The learning target in 'wel eens' is 'eens'; 'wel' there is just part of the fixed phrase. So the two gold sentences move from
wel.set_phrase to eens.ever_sometime (particle eens). wel.set_phrase keeps 'dank u wel', 'wel degelijk'.
"""
import csv
import json
import sys
from collections import Counter
from pathlib import Path

import yaml

sys.path.insert(0, str(Path(__file__).parent))
from apply_review_4 import D, ROOT, restratify  # noqa: E402

MOVE = {
    "tatoeba:11508102:wel": ("tatoeba:11508102:eens", "'wel eens' = ever (in a question); 'wel' only reinforces it."),
    "tatoeba:11524386:wel": ("tatoeba:11524386:eens", "'wel eens' = ever / sometimes."),
}
NEW = [
    ("tatoeba:3635254:wel", "wel.set_phrase", "high", "", "'Dank u wel' = thank you (fixed phrase)."),
    ("cv:5486:wel", "wel.set_phrase", "high", "", "'Dank u wel' = thank you (fixed phrase)."),
    ("tatoeba:7162028:wel", "wel.set_phrase", "high", "", "'wel degelijk' = certainly / most definitely (fixed phrase)."),
    ("cv:15149:wel", "wel.set_phrase", "high", "", "'wel degelijk' = very much so, certainly."),
]


def main():
    pool = {}
    for line in (ROOT / "data/private/particle_pool.jsonl").read_text(encoding="utf-8").splitlines():
        r = json.loads(line)
        pool[r["id"]] = r
    rows = list(csv.DictReader((D / "gold.csv").open(encoding="utf-8-sig")))
    for r in rows:
        if r["id"] in MOVE:
            new_id, note = MOVE[r["id"]]
            r.update(id=new_id, particle="eens", function="eens.ever_sometime", note=note, confidence="high", why_unsure="",
                     review="changed", quality_note="moved from wel.set_phrase: in 'wel eens' the learning target is 'eens'")
    for rid, fn, conf, why, note in NEW:
        b = pool[rid]
        rows.append({"id": rid, "particle": b["particle"], "sentence": b["text"], "translation": b["translation"] or "", "function": fn,
                     "note": note, "confidence": conf, "why_unsure": why, "split": "", "source": b["src"],
                     "review": "new (not yet reviewed)", "quality_note": "", "reviewer_correction": ""})
    restratify(rows)
    with (D / "gold.csv").open("w", newline="", encoding="utf-8-sig") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)

    inv = yaml.safe_load((D / "inventory.yaml").read_text(encoding="utf-8"))
    for p in inv.values():
        for fn in p["functions"]:
            if fn["id"] == "wel.set_phrase":
                fn["label"] = "Fixed phrases (dank u wel, wel degelijk)"
                fn["description"] = ("Part of a fixed expression: dank je/u wel (thank you), wel degelijk (certainly). "
                                     "'wel eens' (ever / sometimes) is classified under eens.ever_sometime, because there 'eens' is the word to learn.")
                fn["cues"] = "dank u wel, wel degelijk"
                fn["english"] = "thanks / certainly"
            if fn["id"] == "eens.ever_sometime":
                fn["description"] = ("At an unspecified time: once (upon a time), formerly ('zoals ik eens was'), ever ('ooit al eens'), sometime. "
                                     "Includes 'wel eens' (ever / sometimes), where 'wel' only reinforces 'eens'. "
                                     "(Not: 'zou wel eens willen weten' = modal wel + particle eens; see wel.would_like.)")
    (D / "inventory.yaml").write_text(yaml.safe_dump(inv, allow_unicode=True, sort_keys=False, width=120), encoding="utf-8")
    n = Counter(r["function"] for r in rows)
    print(f"gold: {len(rows)} rows | eens.ever_sometime {n['eens.ever_sometime']} | wel.set_phrase {n['wel.set_phrase']}")


if __name__ == "__main__":
    main()
