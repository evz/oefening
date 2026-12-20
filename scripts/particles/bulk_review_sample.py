#!/usr/bin/env python3
"""Turn data/private/particle_labels.jsonl into (1) a review sample for a human and (2) a candidate file for the app.

Review sample (content/particles/bulk_review_sample.csv), stratified so it both finds errors and estimates precision:
  - every row with a lint flag
  - a sample of rows where a pass said *.other
  - a sample of rows where the two passes disagree (weighted towards the blurry particles)
  - a random sample of rows where both passes agree with high confidence, per particle (this measures how reliable "agreed" is)
Candidates (data/private/bulk_candidates.jsonl): both passes agree, not *.other, confidence not low, no lint flag.

'wel eens' (ever/sometimes) is taught under eens, so wel-records labeled wel.set_phrase for that phrase are dropped here.
"""
import csv
import json
import random
import re
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent.parent
D = ROOT / "content" / "particles"
rng = random.Random(11)

rows = [json.loads(l) for l in (ROOT / "data/private/particle_labels.jsonl").read_text(encoding="utf-8").splitlines() if l.strip()]
gold = {r["id"] for r in csv.DictReader((D / "gold.csv").open(encoding="utf-8-sig"))}
rows = [r for r in rows if r["id"] not in gold]
dropped = [r for r in rows if r["particle"] == "wel" and r["a"]["function"] == "wel.set_phrase" and re.search(r"\bwel eens\b", r["text"], re.I)]
dropped_ids = {r["id"] for r in dropped}
rows = [r for r in rows if r["id"] not in dropped_ids]

is_other = lambda r: r["a"]["function"].endswith(".other") or r["b"]["function"].endswith(".other")
candidates = [r for r in rows if r["agree"] and not is_other(r) and r["a"]["confidence"] != "low" and not r["lint"]]
(ROOT / "data/private/bulk_candidates.jsonl").write_text("\n".join(json.dumps(r, ensure_ascii=False) for r in candidates) + "\n", encoding="utf-8")

picked, reason = {}, {}


def take(rs, why):
    for r in rs:
        if r["id"] not in picked:
            picked[r["id"]] = r
            reason[r["id"]] = why


take([r for r in rows if r["lint"]], "lint: " + "/".join(sorted({x for r in rows if r["lint"] for x in r["lint"]})))
take(rng.sample([r for r in rows if is_other(r)], 30), "a pass said .other")
dis = defaultdict(list)
for r in rows:
    if not r["agree"] and not is_other(r):
        dis[r["particle"]].append(r)
weights = {"wel": 18, "gewoon": 10, "eens": 8, "toch": 8, "maar": 6, "eigenlijk": 5, "even": 3, "nou": 2}
for p, n in weights.items():
    take(rng.sample(dis[p], min(n, len(dis[p]))), "the two passes disagree")
agreed = defaultdict(list)
for r in candidates:
    agreed[r["particle"]].append(r)
for p, rs in agreed.items():
    take(rng.sample(rs, min(7, len(rs))), "both passes agree (random, to measure precision)")

out = []
for r in picked.values():
    out.append({"id": r["id"], "particle": r["particle"], "sentence": r["text"], "translation": r["translation"] or "",
                "function": r["a"]["function"], "other_pass_function": r["b"]["function"] if not r["agree"] else "",
                "model_note": r["a"]["note"], "model_confidence": r["a"]["confidence"], "why_in_sample": reason[r["id"]],
                "source": r["src"], "reviewer_correction": ""})
out.sort(key=lambda x: (x["why_in_sample"][:8], x["particle"]))
with (D / "bulk_review_sample.csv").open("w", newline="", encoding="utf-8-sig") as f:
    w = csv.DictWriter(f, fieldnames=list(out[0].keys()))
    w.writeheader()
    w.writerows(out)
print(f"{len(rows)} bulk rows | dropped {len(dropped)} 'wel eens' set_phrase rows | candidates (usable): {len(candidates)}")
print(f"review sample: {len(out)} rows ->", D / "bulk_review_sample.csv")
print(dict(Counter(r["why_in_sample"].split(":")[0].split(" (")[0] for r in out)))
