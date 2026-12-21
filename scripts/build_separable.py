#!/usr/bin/env python3
"""Build public/data/separable.json: fill-the-gap sentences for separable verbs.

For every verb in vocab.json whose main-clause forms have two words ("bied aan"), find Tatoeba sentences that
use it in one of three constructions and blank out the verb part(s):

  main      "Hij zet de tv ___ ___."   two gaps: finite verb + particle (particle ends the sentence)
  perfect   "Ik ben vroeg ___."         one gap: the participle (opgestaan), after an auxiliary
  attached  "Ik moet vroeg ___."        one gap: infinitive or subordinate-clause form (opstaan, opstaat)

Dutch-tagged sentences are preferred over Flemish ones (see build_vocab.sentence_rank).
"""
import json
import re
import sys
from collections import defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import build_vocab as bv  # noqa: E402

OUT = bv.ROOT / "public" / "data" / "separable.json"
PER_KIND = 2
MAX_INFINITIVE = 1  # "attached" sentences that only need the infinitive give the least practice: at most one per verb, last
AUX = {"heb", "hebt", "heeft", "hebben", "had", "hadden", "ben", "bent", "is", "zijn", "was", "waren", "word", "wordt", "worden", "werd", "werden"}
TOKEN = re.compile(r"[\w’']+")


def bare(nl):
    return re.sub(r"\s*\([^)]*\)", "", nl).strip()


def verb_specs(vocab):
    specs = []
    for it in vocab:
        c = it.get("conj")
        if not c or " " not in c["present"]["ik"]:
            continue
        pairs = set()  # (finite verb token, particle)
        tense_of = defaultdict(set)  # finite verb token -> {"o.t.t.", "o.v.t."}
        for tense, label in (("present", "o.t.t."), ("past", "o.v.t.")):
            for form in c[tense].values():
                parts = form.lower().split()
                if len(parts) == 2:
                    pairs.add((parts[0], parts[1]))
                    tense_of[parts[0]].add(label)
        particles = {p for _, p in pairs}
        if len(particles) != 1:
            continue
        particle = particles.pop()
        attached = {bare(it["nl"]).lower()} | {particle + v for v, _ in pairs}
        specs.append({
            "id": it["id"],
            "nl": bare(it["nl"]),
            "en": it["en"][0],
            "particle": particle,
            "pairs": pairs,
            "participle": c["perfect"]["participle"].lower(),
            "attached": attached,
            "gloss": set().union(*(bv.toks(g) for g in it["en"])),
            "infinitive": bare(it["nl"]).lower(),
            "tense_of": dict(tense_of),
            "particle_stem": particle,
        })
    return specs


def segments_for(sentence, spans):
    """spans: list of (start, end) char ranges to blank out, in order -> (segments, answers)."""
    segs, answers, pos = [], [], 0
    for a, b in spans:
        segs.append(sentence[pos:a])
        answers.append(sentence[a:b])
        pos = b
    segs.append(sentence[pos:])
    return segs, answers


def match(spec, sentence):
    """Yield (kind, spans) for each construction of the verb found in the sentence."""
    toks = [(m.group().lower(), m.start(), m.end()) for m in TOKEN.finditer(sentence)]
    words = [t[0] for t in toks]
    out = []

    def tense(token):
        t = spec["tense_of"].get(token)
        return next(iter(t)) if t and len(t) == 1 else None

    # main clause: finite verb ... particle, particle is the last word. "daar/hier/waar ... mee" is a
    # prepositional adverb, not the particle.
    if words[-1] == spec["particle"] and not set(words) & {"daar", "hier", "waar"}:
        for k, w in enumerate(words[:-1]):
            if (w, spec["particle"]) in spec["pairs"]:
                out.append(("main", [(toks[k][1], toks[k][2]), (toks[-1][1], toks[-1][2])], tense(w)))
                break
    # perfect: auxiliary before the participle
    for k, w in enumerate(words):
        if w == spec["participle"] and any(x in AUX for x in words[:k]):
            out.append(("perfect", [(toks[k][1], toks[k][2])], "voltooid deelwoord"))
            break
    # attached: infinitive or subordinate-clause finite form
    for k, w in enumerate(words):
        if w in spec["attached"]:
            hint = "infinitief" if w == spec["infinitive"] else tense(w[len(spec["particle"]):])
            out.append(("attached", [(toks[k][1], toks[k][2])], hint))
            break
    return out


def main():
    vocab = json.loads((bv.OUT).read_text(encoding="utf-8"))
    exclude = {int(x) for x in (bv.load_overrides().get("separable_exclude") or [])}
    specs = verb_specs(vocab)
    print(f"{len(specs)} separable verbs; loading tatoeba ...", flush=True)
    nld, links, eng, _ = bv.load_tatoeba()

    best = defaultdict(list)  # (verb id, kind) -> [(rank, sentence id, segs, answers)]
    for sid, text in nld.items():
        if sid in exclude or bv.TAGS.get(sid, set()) & bv.EXAMPLE_EXCLUDE_TAGS or sid not in links:
            continue
        if not any(b in eng for b in links[sid]) or text[-1] not in ".?!":
            continue
        n = len(TOKEN.findall(text))
        if not 4 <= n <= 14:
            continue
        low = text.lower()
        for spec in specs:
            if spec["particle"] not in low and spec["participle"] not in low and not any(a in low for a in spec["attached"]):
                continue
            matches = match(spec, text)
            if not matches:
                continue
            # homographs (uitrusten = to rest / to equip): rank sentences whose translation shares a word with
            # the verb's meaning first
            english = next(eng[b] for b in links[sid] if b in eng)
            sense = 0 if bv.toks(english) & spec["gloss"] else 1
            for kind, spans, hint in matches:
                segs, answers = segments_for(text, spans)
                best[(spec["id"], kind)].append(((sense,) + bv.sentence_rank(sid, n), sid, segs, answers, hint))

    by_id = {s["id"]: s for s in specs}
    items = []
    weak = []
    for (vid, kind), cands in sorted(best.items()):
        cands.sort(key=lambda c: (c[4] == "infinitief", c[0]))  # finite subordinate forms before infinitives
        if cands[0][0][0] == 0:  # at least one sentence matches the verb's meaning: drop the doubtful ones
            cands = [c for c in cands if c[0][0] == 0]
        seen = set()
        for _, sid, segs, answers, hint in cands:
            if sid in seen:
                continue
            seen.add(sid)
            mine = [i for i in items if i["verbId"] == vid and i["kind"] == kind]
            if len(mine) >= PER_KIND:
                break
            if hint == "infinitief" and sum(1 for i in mine if i.get("hint") == "infinitief") >= MAX_INFINITIVE:
                continue
            e = next(eng[b] for b in links[sid] if b in eng)
            spec = by_id[vid]
            if _ >= (1,):
                weak.append(f"{spec['nl']} [{kind}] {e}")
            items.append({
                "id": f"sep-{vid}-{kind}-{sid}",
                "verbId": vid,
                "verb": spec["nl"],
                "en": spec["en"],
                "kind": kind,
                "segments": segs,
                "answers": answers,
                **({"hint": hint} if hint else {}),
                "translation": e,
                "src": f"tatoeba:{sid}",
            })

    OUT.write_text(json.dumps(items, ensure_ascii=False, indent=1), encoding="utf-8")
    kinds = defaultdict(int)
    for i in items:
        kinds[i["kind"]] += 1
    covered = {i["verbId"] for i in items}
    print(f"wrote {len(items)} sentences -> {OUT}  {dict(kinds)}")
    print(f"verbs with at least one sentence: {len(covered)}/{len(specs)}")
    print(f"sentences whose translation shares no word with the verb's meaning: {len(weak)} (see data/private/separable_weak.md)")
    (bv.PRIV / "separable_weak.md").write_text("\n".join(f"- {w}" for w in weak) + "\n", encoding="utf-8")
    print("verbs with none:", [s["nl"] for s in specs if s["id"] not in covered])
    per = defaultdict(set)
    for i in items:
        per[i["verbId"]].add(i["kind"])
    print("verbs missing a kind:", {by_id[v]["nl"]: sorted({"main", "perfect", "attached"} - k) for v, k in per.items() if len(k) < 3})


if __name__ == "__main__":
    main()
