#!/usr/bin/env python3
"""Label the particle pool with the local LLM: two independent passes (different few-shot examples), plus a naturalness judgment.

usage: label_bulk.py [--limit N] [--workers K] [--out PATH]
Resumable: records already present in the output file are skipped. Gold rows (human-reviewed) are not labeled again.
"""
import csv
import json
import random
import sys
import threading
import time
import urllib.request
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent.parent
D = ROOT / "content" / "particles"
POOL = ROOT / "data" / "private" / "particle_pool.jsonl"
HOST = "http://the-area.local:11434/api/chat"
MODEL = __import__("os").environ.get("OLLAMA_MODEL", "qwen3.8:latest")
SHOTS = 16

# The model cannot judge naturalness (it passed 5 of 6 sentences a reviewer found broken), so only rules that are right when they fire.
import re

LINT_RULES = [
    ("dt-error", re.compile(r"(?i)\b(je|jij|hij|zij|ze|het|u) (vind|word|blijf|antwoord|rijd|bied)\b")),
    ("dt-error", re.compile(r"(?i)\b(hij|zij|ze|het|u) (heb|ben)\b")),
    ("belgian", re.compile(r"(?i)\b(gij|ge|zijt|hebt ge|zijt ge|kunt ge|moet ge|zult ge|ulder|mij?ne)\b")),
    ("archaic/odd", re.compile(r"(?i)\blaten (ons|we) (maar )?\w+ (zorgen|daar)\b|\blaten ons\b")),
    ("belgian", re.compile(r"(?i)^wel[ ,]|\b(weent?|geraken|zot|amai|allez)\b|\bachterop geraken\b")),
]


def lint(text):
    return sorted({name for name, rx in LINT_RULES if rx.search(text)})


def load():
    inv = yaml.safe_load((D / "inventory.yaml").read_text(encoding="utf-8"))
    gold = list(csv.DictReader((D / "gold.csv").open(encoding="utf-8-sig")))
    shots = defaultdict(list)
    for g in gold:
        shots[g["particle"]].append(g)
    return inv, gold, shots


def prompt(particle, fns, shots, sentence):
    lines = [f'You label how the Dutch word "{particle}" is used in a sentence. Choose exactly one function id.\n', "Functions:"]
    for fn in fns:
        lines.append(f'- {fn["id"]} [{fn["kind"]}] {fn["label"]}: {fn["description"]}'
                     + (f' Typical cues: {fn["cues"]}.' if fn["cues"] else ""))
    lines.append("\nLabeled examples:")
    for s in shots:
        lines.append(f'Sentence: {s["sentence"]}\n-> {s["function"]}  ({s["note"]})')
    lines.append(f"\nNow label this one.\nSentence: {sentence}")
    lines.append('Answer as JSON: {"function": <id>, "confidence": "high"|"medium"|"low", '
                 '"note": <one short English sentence about what the word adds here>}')
    return "\n".join(lines)


def chat(content, schema, retries=3):
    payload = {"model": MODEL, "stream": False, "think": False, "format": schema,
               "messages": [{"role": "user", "content": content}], "options": {"temperature": 0.1, "num_ctx": 8192}}
    last = None
    for attempt in range(retries):
        try:
            req = urllib.request.Request(HOST, json.dumps(payload).encode(), {"Content-Type": "application/json"})
            return json.loads(json.load(urllib.request.urlopen(req, timeout=600))["message"]["content"])
        except Exception as e:  # noqa: BLE001
            last = e
            time.sleep(2 * (attempt + 1))
    raise RuntimeError(f"model call failed: {last}")


def pick_shots(rows, rng, n=SHOTS):
    """One example of every function first (so rare functions are never missing from the prompt), then random fill up to n."""
    by = defaultdict(list)
    for r in rows:
        by[r["function"]].append(r)
    first = [rng.choice(v) for v in by.values()]
    rng.shuffle(first)
    rest = [r for r in rows if r not in first]
    rng.shuffle(rest)
    return (first + rest)[: max(n, len(first))]


def label(inv, shots, rec, which, light=False):
    """light=True: function id only (second pass; the note and confidence are not needed to check agreement)."""
    fns = inv[rec["particle"]]["functions"]
    rng = random.Random(f'{rec["id"]}|{which}')
    ex = pick_shots(shots[rec["particle"]], rng)
    fn = {"type": "string", "enum": [f["id"] for f in fns]}
    if light:
        schema = {"type": "object", "properties": {"function": fn}, "required": ["function"]}
        text = prompt(rec["particle"], fns, ex, rec["text"]).rsplit("Answer as JSON", 1)[0] + 'Answer as JSON: {"function": <id>}'
    else:
        schema = {"type": "object", "properties": {"function": fn, "confidence": {"type": "string", "enum": ["high", "medium", "low"]},
                  "note": {"type": "string"}}, "required": ["function", "confidence", "note"]}
        text = prompt(rec["particle"], fns, ex, rec["text"])
    return chat(text, schema)


def main():
    args = sys.argv[1:]
    get = lambda k, d: args[args.index(k) + 1] if k in args else d
    limit, workers = int(get("--limit", 0)), int(get("--workers", 1))
    ids_file = get("--ids-file", None)
    single = "--single" in args  # one pass only (the model's own confidence is the uncertainty signal)
    out_path = Path(get("--out", str(ROOT / "data" / "private" / "particle_labels.jsonl")))
    inv, gold, shots = load()
    gold_ids = {g["id"] for g in gold}
    recs = [json.loads(l) for l in POOL.read_text(encoding="utf-8").splitlines()]
    recs = [r for r in recs if r["id"] not in gold_ids]
    if ids_file:
        wanted = {x.strip() for x in Path(ids_file).read_text(encoding="utf-8").splitlines() if x.strip()}
        recs = [r for r in recs if r["id"] in wanted]
    done = set()
    if out_path.exists():
        done = {json.loads(l)["id"] for l in out_path.read_text(encoding="utf-8").splitlines() if l.strip()}
    todo = [r for r in recs if r["id"] not in done]
    if limit:
        random.Random(1).shuffle(todo)
        todo = todo[:limit]
    print(f"{len(recs)} pool records, {len(done)} already labeled, {len(todo)} to do, workers={workers}", flush=True)
    lock, count, t0 = threading.Lock(), [0], time.time()
    out = out_path.open("a", encoding="utf-8")

    def work(rec):
        try:
            a = label(inv, shots, rec, "A")
            b = None if single else label(inv, shots, rec, "B", light=True)
        except Exception as e:  # noqa: BLE001
            print("FAILED", rec["id"], e, flush=True)
            return
        row = {**{k: rec[k] for k in ("id", "particle", "text", "translation", "src", "dialect")}, "a": a, "b": b,
               "agree": None if b is None else a["function"] == b["function"], "lint": lint(rec["text"])}
        with lock:
            out.write(json.dumps(row, ensure_ascii=False) + "\n")
            out.flush()
            count[0] += 1
            if count[0] % 100 == 0:
                rate = count[0] / (time.time() - t0)
                print(f"{count[0]}/{len(todo)}  {rate:.2f} records/s  eta {(len(todo) - count[0]) / rate / 60:.0f} min", flush=True)

    with ThreadPoolExecutor(workers) as ex:
        list(ex.map(work, todo))
    print(f"done: {count[0]} labeled in {(time.time() - t0) / 60:.1f} min", flush=True)


if __name__ == "__main__":
    main()
