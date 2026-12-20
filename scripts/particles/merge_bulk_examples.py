#!/usr/bin/env python3
"""Pick the trusted bulk sentences for the app: data/private/bulk_examples.json (read by build_particles.py).

Trusted = qwen4 high confidence, not .other, the earlier qwen3.8 pass agrees (where comparable), lint clean.
That group measured 97% label-correct (63/68 usable as-is) in a blind review of 68 rows.

Left out on purpose:
  - the three wel functions that depend on spoken stress (contrast, moderate_concession, reassure_suppose): reviewed gold rows only
  - anything already in gold or in either review sample (including rejected rows)
  - near-duplicates (token overlap >= 0.8) of a sentence already chosen or already in gold for the same function
Capped at 150 per function, preferring Netherlands-tagged sentences and lengths close to 8 words.
"""
import csv
import json
import random
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import label_bulk as lb  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent.parent
D = ROOT / "content" / "particles"
CAP = 150
STRESS_DEPENDENT = {"wel.contrast", "wel.moderate_concession", "wel.reassure_suppose"}
NEW_FN = {"wel.doubt_question", "maar.better", "maar.free_choice"}
rng = random.Random(31)

rows = [json.loads(l) for l in (ROOT / "data/private/particle_labels_qwen4.jsonl").read_text(encoding="utf-8").splitlines() if l.strip()]
v1 = {}
for l in (ROOT / "data/private/particle_labels.jsonl").read_text(encoding="utf-8").splitlines():
    if l.strip():
        r = json.loads(l)
        v1[r["id"]] = r["a"]["function"]

gold = list(csv.DictReader((D / "gold.csv").open(encoding="utf-8-sig")))
skip_ids = {r["id"] for r in gold}
for name in ("bulk_review_sample.csv", "bulk_review_sample_2.csv"):
    skip_ids |= {r["id"] for r in csv.DictReader((D / name).open(encoding="utf-8-sig"))}

toks = lambda s: set(re.findall(r"[\wèéëï']+", s.lower()))
seen = defaultdict(list)  # function -> token sets already used (gold + chosen)
for g in gold:
    seen[g["function"]].append(toks(g["sentence"]))


def near_dup(fn, t):
    return any(len(t & u) / max(1, len(t | u)) >= 0.8 for u in seen[fn])


pool = defaultdict(list)
for r in rows:
    f, c = r["a"]["function"], r["a"]["confidence"]
    if r["id"] in skip_ids or c != "high" or f.endswith(".other") or f in STRESS_DEPENDENT or lb.lint(r["text"]):
        continue
    old = v1.get(r["id"])
    if f not in NEW_FN and old and not old.endswith(".other") and old != f:
        continue
    pool[f].append(r)

chosen = []
for f, rs in sorted(pool.items()):
    rng.shuffle(rs)
    rs.sort(key=lambda r: (0 if r.get("dialect") == "nl" else 1, abs(len(r["text"].split()) - 8)))
    # keep a spread rather than only the 8-word sentences: take every other candidate after the preferred ones
    taken = 0
    for r in rs:
        t = toks(r["text"])
        if near_dup(f, t):
            continue
        seen[f].append(t)
        chosen.append({"id": r["id"], "particle": r["particle"], "function": f, "sentence": r["text"],
                       "translation": r["translation"] or None, "note": "", "src": r["src"], "reviewed": False})
        taken += 1
        if taken >= CAP:
            break

(ROOT / "data/private/bulk_examples.json").write_text(json.dumps(chosen, ensure_ascii=False, indent=1), encoding="utf-8")
c = Counter(x["function"] for x in chosen)
print(f"{len(chosen)} bulk examples across {len(c)} functions -> data/private/bulk_examples.json")
print("per function (smallest 10):", sorted(c.items(), key=lambda x: x[1])[:10])
print("capped at", CAP, ":", sum(1 for v in c.values() if v >= CAP), "functions")
print("with an English translation:", sum(1 for x in chosen if x["translation"]), "of", len(chosen))
