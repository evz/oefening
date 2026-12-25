#!/usr/bin/env python3
"""Add namespaced tags to every row of data/private/npo_corpus.jsonl (in place, idempotent).

Any exercise builder can filter on these; none of them needs its own pipeline.

  particle:<p>        a modal-particle candidate (same list and filters as scripts/particles/build_pool.py)
  sep:<verb id>       a separable verb of public/data/vocab.json in a construction build_separable.py recognises
  vocab:<id>          a content word (noun / verb / adj / adv) of public/data/vocab.json, any inflected form
  form:question | imperative | exclamation | statement
  len:short (<=4 words) | medium (5-9) | long (10+)
  chunk               a short utterance (<=5 words) that recurs in 3+ episodes: a phrase-card candidate
  q:fragment          no end punctuation, lowercase start, or non-dialogue leftovers; builders should skip
  q:ellipsis          trails off ("Ik dacht...")
  q:name_heavy        two or more capitalised words mid-sentence (mostly names)
  q:long              over 25 words, usually a run-on of two speakers
"""
import json
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "particles"))
import build_separable as bs  # noqa: E402
import build_pool  # noqa: E402

from common import CORPUS, ROOT, TOKEN, load_corpus  # noqa: E402

CONTENT_POS = {"noun", "verb", "adj", "adv"}
# 2nd-person / first-person-plural openers that mark an imperative when the sentence starts with a bare verb stem
IMPERATIVE_LEAD = re.compile(r"^(kom|ga|zeg|doe|kijk|luister|wacht|laat|neem|geef|blijf|hou|let|stop|pak|bel|loop|leg|zet|haal|help|ruim|ophouden|rustig)\b", re.I)
SUBJECT = {"ik", "je", "jij", "u", "we", "wij", "jullie", "ze", "zij", "hij", "men", "het", "dat", "dit", "er", "die", "wat", "wie"}


def build_vocab_index(vocab):
    """surface form -> [vocab ids] for content words (single-word entries only)."""
    index = defaultdict(set)
    for it in vocab:
        if it["pos"] not in CONTENT_POS:
            continue
        nl = bs.bare(it["nl"]).lower()
        forms = {nl} if " " not in nl else set()
        c = it.get("conj")
        if c:
            for tense in ("present", "past"):
                for f in c[tense].values():
                    forms.add(f.lower().split()[0])
            forms.add(c["perfect"]["participle"].lower())
        for f in forms:
            if len(f) > 2:
                index[f].add(it["id"])
    return index


def build_sep_index(specs):
    index = defaultdict(list)
    for s in specs:
        for key in {s["particle"], s["participle"]} | s["attached"] | {v for v, _ in s["pairs"]}:
            index[key].append(s)
    return index


def norm_key(text):
    return " ".join(TOKEN.findall(text.lower()))


def main():
    rows = load_corpus()
    vocab = json.loads((ROOT / "public" / "data" / "vocab.json").read_text(encoding="utf-8"))
    vocab_index = build_vocab_index(vocab)
    specs = bs.verb_specs(vocab)
    sep_index = build_sep_index(specs)
    print(f"{len(rows)} rows, {len(specs)} separable verbs, {len(vocab_index)} vocab forms", flush=True)

    # chunks: short utterances recurring in 3+ distinct episodes
    episodes_of = defaultdict(set)
    for r in rows:
        n = len(TOKEN.findall(r["text"]))
        if 1 <= n <= 5:
            episodes_of[norm_key(r["text"])].add(r["mid"])
    chunk_keys = {k for k, v in episodes_of.items() if len(v) >= 3}

    hist = Counter()
    for r in rows:
        text = r["text"]
        toks = [(m.group().lower(), m.start(), m.end()) for m in TOKEN.finditer(text)]
        words = [t[0] for t in toks]
        n = len(words)
        tags = []

        # quality flags first: builders skip anything with q:
        fragment = (not words or text[-1] not in ".?!…" or text[0].islower() or text[0] in "*#-"
                    or (text.upper() == text and n > 1 and text[-1] not in "?!"))
        if fragment:
            tags.append("q:fragment")
        if text.endswith(("...", "…")):
            tags.append("q:ellipsis")
        if sum(1 for w, s, _ in toks if s > 0 and text[s].isupper() and text[:s].rstrip()[-1:] not in ".?!") >= 2:
            tags.append("q:name_heavy")
        if n > 25:
            tags.append("q:long")

        tags.append("len:short" if n <= 4 else "len:medium" if n <= 9 else "len:long")
        if text.endswith("?"):
            tags.append("form:question")
        elif text.endswith("!"):
            tags.append("form:imperative" if IMPERATIVE_LEAD.match(text) and words[0] not in SUBJECT else "form:exclamation")
        elif IMPERATIVE_LEAD.match(text) and n <= 6 and words[0] not in SUBJECT:
            tags.append("form:imperative")
        else:
            tags.append("form:statement")
        if norm_key(text) in chunk_keys:
            tags.append("chunk")

        wordset = set(words)
        for p in build_pool.PARTICLES:
            if p in wordset and build_pool.candidate(p, text, toks):
                tags.append(f"particle:{p}")

        seen_sep = set()
        for w in wordset:
            for spec in sep_index.get(w, ()):
                if spec["id"] not in seen_sep and bs.match(spec, text):
                    seen_sep.add(spec["id"])
        tags += [f"sep:{v}" for v in sorted(seen_sep)]
        ids = set()
        for w in wordset:
            ids |= vocab_index.get(w, set())
        tags += [f"vocab:{v}" for v in sorted(ids)]

        r["tags"] = tags
        for t in tags:
            hist[t.split(":")[0] if t.startswith(("vocab:", "sep:")) else t] += 1

    with CORPUS.open("w", encoding="utf-8") as f:
        for r in rows:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")
    clean = sum(1 for r in rows if not any(t.startswith("q:") for t in r["tags"]))
    print(f"{clean} rows without q: flags")
    for t, c in sorted(hist.items(), key=lambda kv: -kv[1]):
        print(f"  {t:22}{c:8}")


if __name__ == "__main__":
    main()
