#!/usr/bin/env python3
"""Pilot: how well does the local LLM reproduce the gold labels on the held-out (test) rows?

Few-shot: the train rows of the same particle. Output is constrained to that particle's function ids.
Writes data/private/pilot_results.csv and prints agreement.   usage: pilot_label.py [--think] [--shots N]
"""
import csv
import json
import sys
import time
import urllib.request
from collections import Counter, defaultdict
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent.parent
D = ROOT / "content" / "particles"
HOST = "http://the-area.local:11434/api/chat"
MODEL = __import__("os").environ.get("OLLAMA_MODEL", "qwen3.8:latest")


def chat(messages, schema, think=False):
    payload = {"model": MODEL, "stream": False, "think": think, "format": schema, "messages": messages,
               "options": {"temperature": 0.1, "num_ctx": 8192}}
    req = urllib.request.Request(HOST, json.dumps(payload).encode(), {"Content-Type": "application/json"})
    d = json.load(urllib.request.urlopen(req, timeout=600))
    return json.loads(d["message"]["content"])


def build_prompt(particle, fns, shots, sentence):
    lines = [f'You label how the Dutch word "{particle}" is used in a sentence. Choose exactly one function id.\n', "Functions:"]
    for fn in fns:
        lines.append(f'- {fn["id"]} [{fn["kind"]}] {fn["label"]}: {fn["description"]}'
                     + (f' Typical cues: {fn["cues"]}.' if fn["cues"] else ""))
    lines.append("\nLabeled examples:")
    for s in shots:
        lines.append(f'Sentence: {s["sentence"]}\n-> {s["function"]}  ({s["note"]})')
    lines.append(f"\nNow label this one.\nSentence: {sentence}")
    lines.append('Answer as JSON: {"function": <id>, "confidence": "high"|"medium"|"low", "note": <one short English sentence about what the word adds here>}')
    return "\n".join(lines)


def main():
    think = "--think" in sys.argv
    n_shots = int(sys.argv[sys.argv.index("--shots") + 1]) if "--shots" in sys.argv else 16
    inv = yaml.safe_load((D / "inventory.yaml").read_text(encoding="utf-8"))
    gold = list(csv.DictReader((D / "gold.csv").open(encoding="utf-8-sig")))
    train = defaultdict(list)
    for r in gold:
        if r["split"] == "train":
            train[r["particle"]].append(r)
    test_all = [r for r in gold if r["split"] == "test"]
    # The inventory text quotes real sentences. A test row whose words appear there would be answered from the prompt,
    # so only rows with no 3-word run in common with the inventory text are used for evaluation.
    import re
    toks = lambda t: re.findall(r"[\wèéëï']+", t.lower())
    inv_words = toks(" ".join(f"{fn['description']} {fn['cues']}" for p in inv.values() for fn in p["functions"]))
    inv_grams = {tuple(inv_words[i:i + 3]) for i in range(len(inv_words) - 2)}
    leaks = lambda sent: any(tuple(w[i:i + 3]) in inv_grams for w in [toks(sent)] for i in range(len(w) - 2))
    test = [r for r in test_all if not leaks(r["sentence"])]
    print(f"{len(test_all)} test rows, {len(test_all) - len(test)} dropped because the inventory quotes them -> {len(test)} used; "
          f"think={think}, shots<= {n_shots}", flush=True)

    results, t0 = [], time.time()
    for r in test:
        fns = inv[r["particle"]]["functions"]
        import random as _r
        sys.path.insert(0, str(Path(__file__).parent))
        from label_bulk import pick_shots
        shots = pick_shots(train[r["particle"]], _r.Random(r["id"]), n_shots)
        schema = {"type": "object", "properties": {
            "function": {"type": "string", "enum": [f["id"] for f in fns]},
            "confidence": {"type": "string", "enum": ["high", "medium", "low"]},
            "note": {"type": "string"}}, "required": ["function", "confidence", "note"]}
        out = chat([{"role": "user", "content": build_prompt(r["particle"], fns, shots, r["sentence"])}], schema, think)
        results.append({**r, "pred": out["function"], "pred_conf": out["confidence"], "pred_note": out["note"],
                        "ok": out["function"] == r["function"]})
    dt = time.time() - t0

    kind = {f["id"]: f["kind"] for p in inv.values() for f in p["functions"]}
    acc = sum(x["ok"] for x in results) / len(results)
    pk = sum((kind[x["pred"]] == "particle") == (kind[x["function"]] == "particle") for x in results) / len(results)
    print(f"\nexact function agreement: {acc:.0%} ({sum(x['ok'] for x in results)}/{len(results)})  in {dt:.0f}s")
    print(f"agreement on 'particle vs not-particle': {pk:.0%}")
    byp = defaultdict(lambda: [0, 0])
    for x in results:
        byp[x["particle"]][0] += x["ok"]
        byp[x["particle"]][1] += 1
    print("per particle:", {p: f"{a}/{b}" for p, (a, b) in byp.items()})
    byc = defaultdict(lambda: [0, 0])
    for x in results:
        byc[x["pred_conf"]][0] += x["ok"]
        byc[x["pred_conf"]][1] += 1
    print("accuracy by the model's own confidence:", {c: f"{a}/{b}" for c, (a, b) in byc.items()})
    byg = defaultdict(lambda: [0, 0])
    for x in results:
        byg[x["confidence"]][0] += x["ok"]
        byg[x["confidence"]][1] += 1
    print("accuracy by MY gold confidence:", {c: f"{a}/{b}" for c, (a, b) in byg.items()})
    print("\nmistakes (gold -> model):")
    for x in results:
        if not x["ok"]:
            print(f'  {x["sentence"][:70]:70} {x["function"]} -> {x["pred"]} ({x["pred_conf"]})')
    tag = "" if MODEL == "qwen3.8:latest" else "_" + MODEL.replace(":", "-").replace("/", "-")
    out = ROOT / "data" / "private" / (f"pilot_results{tag}_think.csv" if think else f"pilot_results{tag}.csv")
    with out.open("w", newline="", encoding="utf-8-sig") as f:
        w = csv.DictWriter(f, fieldnames=list(results[0].keys()))
        w.writeheader()
        w.writerows(results)


if __name__ == "__main__":
    main()
