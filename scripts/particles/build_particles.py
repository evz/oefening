#!/usr/bin/env python3
"""Build public/data/particles.json for the app from content/particles/{inventory.yaml,gold.csv,sets.yaml}.

Only human-reviewed gold rows are published (review = confirmed or changed). The bulk model labels are not included yet.
"""
import csv
import json
import re
from collections import Counter
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent.parent
D = ROOT / "content" / "particles"
OUT = ROOT / "public" / "data" / "particles.json"

# Functions in the same family can often be swapped in a sentence, so the "which particle fits?" card never offers
# a particle that has a function in the target's family as a wrong answer.
FAMILY = {
    "directive": ["maar.better", "even.softener", "eens.invite_soften", "eens.impatient", "maar.go_ahead", "toch.urge", "nou.impatient", "gewoon.just_simply"],
    "tag": ["toch.confirm_tag", "hè.tag_agree", "wel.of_wel_tag"],
    "protest": ["wel.doubt_question", "toch.surely_obvious", "toch.wh_exclaim", "nou.pressing_question", "eigenlijk.question_anyway"],
    "stance": ["wel.contrast", "wel.reassure_suppose", "wel.moderate_concession", "wel.would_like", "hoor.assert_reassure", "hoor.warn_remind",
               "gewoon.plainly_really", "eigenlijk.reveal", "eigenlijk.hedge", "nou.emphasis", "maar.resigned"],
    "opener": ["nou.well_opener", "nou.nou_ja", "hè.huh_what", "hè.relief_annoyance"],
}
FAMILY_OF = {fn: fam for fam, fns in FAMILY.items() for fn in fns}


def main():
    inv = yaml.safe_load((D / "inventory.yaml").read_text(encoding="utf-8"))
    particles = []
    for pid, p in inv.items():
        fns = [{"id": f["id"], "label": f["label"], "kind": f["kind"], "description": f["description"], "cues": f["cues"],
                "english": f["english"], "family": FAMILY_OF.get(f["id"], "literal")}
               for f in p["functions"] if not f["id"].endswith(".other")]
        particles.append({"id": pid, "summary": p["summary"], "functions": fns})
    valid = {f["id"] for p in particles for f in p["functions"]}

    examples = []
    for r in csv.DictReader((D / "gold.csv").open(encoding="utf-8-sig")):
        if r["review"].startswith("new") or r["function"] not in valid:
            continue
        # the particle must occur in the sentence as a whole word (needed to highlight / blank it)
        if not re.search(rf"(?<![\wèéëï]){re.escape(r['particle'])}(?![\wèéëï])", r["sentence"], re.I):
            continue
        examples.append({"id": r["id"], "particle": r["particle"], "function": r["function"], "sentence": r["sentence"],
                         "translation": r["translation"] or None, "note": r["note"], "src": r["source"]})

    # auto-labeled examples picked by merge_bulk_examples.py (trusted group of the blind review); marked reviewed: false
    bulk_file = ROOT / "data" / "private" / "bulk_examples.json"
    n_bulk = 0
    if bulk_file.exists() and "--no-bulk" not in __import__("sys").argv:
        for e in json.loads(bulk_file.read_text(encoding="utf-8")):
            if e["function"] in valid and re.search(rf"(?<![\wèéëï]){re.escape(e['particle'])}(?![\wèéëï])", e["sentence"], re.I):
                examples.append({k: e[k] for k in ("id", "particle", "function", "sentence", "translation", "note", "src")} | {"reviewed": False})
                n_bulk += 1
    print(f"auto-labeled examples included: {n_bulk}")

    sets = []
    for it in yaml.safe_load((D / "sets.yaml").read_text(encoding="utf-8")):
        for var in it["variants"]:
            assert var.get("function", next(iter(valid))) in valid, var
        sets.append({"id": it["id"], "variants": it["variants"], "questions": it["questions"]})

    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps({"particles": particles, "examples": examples, "sets": sets}, ensure_ascii=False, indent=1), encoding="utf-8")
    per_fn = Counter(e["function"] for e in examples)
    print(f"{len(particles)} particles, {sum(len(p['functions']) for p in particles)} functions, {len(examples)} examples, {len(sets)} sets -> {OUT}")
    print("functions with no example:", sorted(valid - set(per_fn)))
    print("functions with fewer than 3 examples:", {f: n for f, n in per_fn.items() if n < 3})


if __name__ == "__main__":
    main()
