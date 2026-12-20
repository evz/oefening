#!/usr/bin/env python3
"""Label random pool sentences that are NOT in the gold set, to eyeball the labeler in the wild."""
import csv, json, random, sys
from collections import defaultdict
from pathlib import Path
import yaml
sys.path.insert(0, str(Path(__file__).parent))
import pilot_label as pl

ROOT, D = pl.ROOT, pl.D
inv = yaml.safe_load((D / "inventory.yaml").read_text(encoding="utf-8"))
gold = list(csv.DictReader((D / "gold.csv").open(encoding="utf-8-sig")))
gold_ids = {g["id"] for g in gold}
shots = defaultdict(list)
for g in gold:
    shots[g["particle"]].append(g)  # use ALL gold rows as examples here
pool = [json.loads(l) for l in open(ROOT / "data/private/particle_pool.jsonl", encoding="utf-8")]
pool = [r for r in pool if r["id"] not in gold_ids]
random.seed(int(sys.argv[1]) if len(sys.argv) > 1 else 21)
per = int(sys.argv[2]) if len(sys.argv) > 2 else 4
by = defaultdict(list)
for r in pool: by[r["particle"]].append(r)
rows = []
for p in inv:
    for r in random.sample(by[p], min(per, len(by[p]))):
        fns = inv[p]["functions"]
        schema = {"type": "object", "properties": {"function": {"type": "string", "enum": [f["id"] for f in fns]},
                  "confidence": {"type": "string", "enum": ["high", "medium", "low"]}, "note": {"type": "string"}},
                  "required": ["function", "confidence", "note"]}
        ex = random.sample(shots[p], min(14, len(shots[p])))
        out = pl.chat([{"role": "user", "content": pl.build_prompt(p, fns, ex, r["text"])}], schema)
        rows.append((r["id"], p, r["text"], out["function"], out["confidence"], out["note"]))
        print(f"{len(rows):2} {r['id']} | {r['text']}\n     -> {out['function']} ({out['confidence']}): {out['note'][:150]}", flush=True)
json.dump(rows, open(ROOT / "data/private/wild_check.json", "w"), ensure_ascii=False, indent=1)
