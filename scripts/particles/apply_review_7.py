#!/usr/bin/env python3
"""One-off: apply the human review of the bulk sample (content/particles/bulk_review_sample_reviewed.csv).

- reviewed rows join gold.csv (label = reviewer's choice); rows the reviewer rejected or flagged as ungrammatical / unnatural / Belgian are left out
- three functions the reviewer found missing are added to the inventory:
    wel.doubt_question, maar.better, maar.free_choice
- the model's English note is dropped where the label changed or the reviewer flagged the note (it described the old label)
"""
import csv
import re
import sys
from collections import Counter
from pathlib import Path

import yaml

sys.path.insert(0, str(Path(__file__).parent))
from apply_review_4 import D, restratify  # noqa: E402

NEW_FUNCTIONS = {
    "wel": dict(id="wel.doubt_question", kind="particle", label="Doubt in a question (…wel…?)",
                description="In yes/no questions, unstressed 'wel' expresses doubt or skepticism about whether something is so, or even possible "
                            "('Kan je het wel verstaan?' = can you even understand it?; 'Is dat wel zo slim?' = is that really so smart?). "
                            "Not stressed contrast.",
                cues="yes/no question with wel: kan je het wel ..., is dat wel zo ..., weet je wel ..., zou je ... wel ...?",
                english="even / really / actually (doubting)"),
    "maar:better": dict(id="maar.better", kind="particle", label="Had better (maar beter)",
                        description="Fixed advice construction: recommends the better of the options ('je kunt maar beter ...' = you had better ...).",
                        cues="je kunt/kan/gaat/moet maar beter + verb", english="had better"),
    "maar:free": dict(id="maar.free_choice", kind="adverb", label="Free choice (wanneer/wie … maar)",
                      description="After a wh-word: any choice is fine ('wanneer je maar wilt' = whenever you like; 'wie je maar wilt' = whoever you like).",
                      cues="wanneer/wie/wat/waar/hoe ... maar (wilt / uitkomt)", english="whenever / whoever / however"),
}
for f in NEW_FUNCTIONS.values():
    f.update(confidence="medium", why_unsure="Added after the bulk review; few examples so far.", reviewed=False)

OVERRIDE_FN = {  # sentence id -> function (new functions)
    **{f"tatoeba:{i}:maar": "maar.better" for i in (12315989, 13409733, 4570884, 4559172, 1497378, 12333740)},
    **{f"tatoeba:{i}:maar": "maar.free_choice" for i in (4558322, 1478437, 408217)},
    **{f"tatoeba:{i}:wel": "wel.doubt_question" for i in (12333326, 11555978, 7536576, 8075013)},
}
NOTES = {
    "maar.better": "'maar beter' = had better.", "maar.free_choice": "'wanneer/wie ... maar' = whenever / whoever.",
    "wel.doubt_question": "Unstressed 'wel' in a yes/no question: doubt, 'even / really'.",
}
BAD_SENTENCE = {"ungrammatical", "unnatural", "belgian"}


def parse(c):
    c = c.strip()
    parts = [p.strip() for p in c.split("|")]
    flags = re.findall(r"FLAG \(([^)]+)\)", c)
    reject = bool(parts and parts[0].upper().startswith("REPLACE"))
    m = re.search(r"CHANGE\s*->\s*([\w\.è]+)", c)
    k = re.search(r"KEEP\s*\(([\w\.è]+)\)", c)
    return reject, flags, (m.group(1) if m else None), (k.group(1) if k else None), bool(m)


def main():
    inv = yaml.safe_load((D / "inventory.yaml").read_text(encoding="utf-8"))
    for key, f in NEW_FUNCTIONS.items():
        pid = key.split(":")[0]
        fns = inv[pid]["functions"]
        if not any(x["id"] == f["id"] for x in fns):
            fns.insert(len(fns) - 1, dict(f))  # before the .other entry
    (D / "inventory.yaml").write_text(yaml.safe_dump(inv, allow_unicode=True, sort_keys=False, width=120), encoding="utf-8")
    valid = {f["id"] for p in inv.values() for f in p["functions"]}

    gold = list(csv.DictReader((D / "gold.csv").open(encoding="utf-8-sig")))
    have = {r["id"] for r in gold}
    stats = Counter()
    for r in csv.DictReader((D / "bulk_review_sample_reviewed.csv").open(encoding="utf-8-sig")):
        reject, flags, changed_to, kept, was_change = parse(r["reviewer_correction"])
        if reject:
            stats["rejected (REPLACE)"] += 1
            continue
        if set(flags) & BAD_SENTENCE:
            stats["left out (ungrammatical / unnatural / Belgian)"] += 1
            continue
        fn = OVERRIDE_FN.get(r["id"]) or changed_to or kept or r["function"]
        assert fn in valid, (r["id"], fn)
        label_changed = was_change or r["id"] in OVERRIDE_FN or fn != r["function"]
        note = NOTES.get(fn, "") if r["id"] in OVERRIDE_FN else ("" if (label_changed or "note" in flags) else r["model_note"])
        why = r["reviewer_correction"][:200] if "ambiguous" in flags else ""
        quality = "; ".join(f"{f}: {r['reviewer_correction'][:140]}" for f in flags if f in ("translation", "note")) 
        gold.append({"id": r["id"], "particle": r["particle"], "sentence": r["sentence"],
                     "translation": "" if "translation" in flags else r["translation"], "function": fn, "note": note,
                     "confidence": "medium" if "ambiguous" in flags else "high", "why_unsure": why, "split": "", "source": r["source"],
                     "review": "changed" if label_changed else "confirmed", "quality_note": quality, "reviewer_correction": r["reviewer_correction"]})
        assert r["id"] not in have, r["id"]
        stats["added to gold"] += 1
    restratify(gold)
    with (D / "gold.csv").open("w", newline="", encoding="utf-8-sig") as f:
        w = csv.DictWriter(f, fieldnames=list(gold[0].keys()))
        w.writeheader()
        w.writerows(gold)
    print(dict(stats))
    c = Counter(r["split"] for r in gold)
    print(f"gold: {len(gold)} rows | split {dict(c)} | review {dict(Counter(r['review'] for r in gold))}")
    n = Counter(r["function"] for r in gold)
    print("new functions:", {k: n[k] for k in ("wel.doubt_question", "maar.better", "maar.free_choice")})
    print("functions with no test row:", sorted(f for f in valid if not f.endswith(".other") and not any(r["split"] == "test" and r["function"] == f for r in gold)))


if __name__ == "__main__":
    main()
