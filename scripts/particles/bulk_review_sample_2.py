#!/usr/bin/env python3
"""Second review sample, from the qwen4 labels (data/private/particle_labels_qwen4.jsonl).

Groups (each sampled separately so precision can be measured per trust level):
  trusted   qwen4 high confidence, not .other, the earlier qwen3.8 pass agrees, no lint flag   (the group we hope to use as-is)
  medium    qwen4 medium confidence
  differs   qwen4 high confidence, but the earlier qwen3.8 pass labeled it differently
  other     qwen4 says .other
Rows already reviewed (gold, or in the first sample) are excluded.
"""
import csv
import json
import random
import sys
from collections import Counter, defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import label_bulk as lb  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent.parent
D = ROOT / "content" / "particles"
rng = random.Random(23)

rows = [json.loads(l) for l in (ROOT / "data/private/particle_labels_qwen4.jsonl").read_text(encoding="utf-8").splitlines() if l.strip()]
v1 = {}
for l in (ROOT / "data/private/particle_labels.jsonl").read_text(encoding="utf-8").splitlines():
    if l.strip():
        r = json.loads(l)
        v1[r["id"]] = r["a"]["function"]
done = {r["id"] for r in csv.DictReader((D / "gold.csv").open(encoding="utf-8-sig"))}
done |= {r["id"] for r in csv.DictReader((D / "bulk_review_sample.csv").open(encoding="utf-8-sig"))}
NEW = {"wel.doubt_question", "maar.better", "maar.free_choice"}

groups = defaultdict(list)
for r in rows:
    if r["id"] in done:
        continue
    f, c = r["a"]["function"], r["a"]["confidence"]
    old = v1.get(r["id"])
    if f.endswith(".other"):
        groups["other"].append(r)
    elif c != "high":
        groups["medium"].append(r)
    elif old and f not in NEW and not old.endswith(".other") and old != f:
        groups["differs"].append(r)
    elif not lb.lint(r["text"]):
        groups["trusted"].append(r)

picked = {}


def take(group, per_particle):
    by = defaultdict(list)
    for r in groups[group]:
        by[r["particle"]].append(r)
    for p, n in per_particle.items():
        for r in rng.sample(by[p], min(n, len(by[p]))):
            picked[r["id"]] = (r, group)


take("trusted", {p: 7 for p in ["eens", "maar", "wel", "even", "toch", "nou", "gewoon", "eigenlijk", "hè"]} | {"hoor": 5})
take("medium", {"wel": 10, "gewoon": 6, "eigenlijk": 5, "toch": 5, "maar": 3, "even": 1})
take("differs", {"wel": 8, "maar": 4, "toch": 4, "gewoon": 4})
take("other", {"wel": 3, "eens": 3, "maar": 2, "even": 2})

LABEL = {"trusted": "qwen4 confident, qwen3.8 agrees (random: measures precision)", "medium": "qwen4 medium confidence",
         "differs": "qwen4 confident but qwen3.8 differs", "other": "qwen4 says .other"}
out = []
for r, g in picked.values():
    out.append({"id": r["id"], "particle": r["particle"], "sentence": r["text"], "translation": r["translation"] or "",
                "function": r["a"]["function"], "other_pass_function": v1.get(r["id"], "") if g == "differs" else "",
                "model_note": r["a"]["note"], "model_confidence": r["a"]["confidence"], "why_in_sample": LABEL[g], "source": r["src"],
                "reviewer_correction": ""})
rng.shuffle(out)
# Blind review: the reviewer must not see which group a row is in (or the model's confidence), or "confident" rows get less scrutiny
# and the precision numbers would be inflated. The key is kept privately for the analysis.
(ROOT / "data/private/bulk_sample_2_key.json").write_text(
    json.dumps({r["id"]: {"group": r["why_in_sample"], "confidence": r["model_confidence"], "qwen38": r["other_pass_function"]} for r in out},
               ensure_ascii=False, indent=1), encoding="utf-8")
public = ["id", "particle", "sentence", "translation", "function", "model_note", "source", "reviewer_correction"]
with (D / "bulk_review_sample_2.csv").open("w", newline="", encoding="utf-8-sig") as f:
    w = csv.DictWriter(f, fieldnames=public, extrasaction="ignore")
    w.writeheader()
    w.writerows(out)
print(f"{len(out)} rows -> {D / 'bulk_review_sample_2.csv'}")
print({LABEL[g].split(' (')[0]: n for g, n in Counter(g for _, g in picked.values()).items()})
print("pool sizes:", {g: len(v) for g, v in groups.items()})
