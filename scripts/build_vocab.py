#!/usr/bin/env python3
"""Build public/data/vocab.json from the glossary word list + open data.

Inputs  (all local):
  data/private/glossary.csv   word list + article from the book (book translations are only used to pick
                              among Wiktionary senses and to flag disagreements; they are never published)
  data/raw/*                  kaikki.org Dutch extract, Tatoeba sentences
  scripts/overrides.yaml      hand-written fixes
Outputs:
  public/data/vocab.json
  data/private/review.md      entries that need a human look
  data/private/phrase_candidates.csv  multi-word glossary entries for build_phrases.py
"""
import csv
import json
import re
import sys
from collections import defaultdict
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
RAW = ROOT / "data" / "raw"
PRIV = ROOT / "data" / "private"
OUT = ROOT / "public" / "data" / "vocab.json"

STOP = {"to", "the", "a", "an", "of", "be", "one", "s", "in", "on", "oneself", "something", "someone", "for"}
BAD_SENSE_TAGS = {"archaic", "obsolete", "dated", "rare", "vulgar", "offensive", "dialectal", "nonstandard", "form-of", "alt-of", "misspelling"}
SKIP_FORM_TAGS = {"table-tags", "inflection-template", "class", "archaic", "Flanders", "colloquial", "subjunctive", "imperative", "obsolete", "dialectal"}
PERSONS = ["ik", "jij", "u", "hij/zij/het", "wij", "jullie", "zij"]


class _Loader(yaml.SafeLoader):
    """YAML without bool coercion: bare `on`, `yes`, `no` in the overrides are English words."""


_Loader.yaml_implicit_resolvers = {
    k: [(tag, rx) for tag, rx in v if tag != "tag:yaml.org,2002:bool"]
    for k, v in yaml.SafeLoader.yaml_implicit_resolvers.items()
}


def load_overrides():
    ov = yaml.load((Path(__file__).parent / "overrides.yaml").read_text(), Loader=_Loader) or {}
    lists = [v.get("en") for v in (ov.get("entries") or {}).values()] + list((ov.get("phrases") or {}).values())
    for en in lists:
        if en is not None and not all(isinstance(x, str) for x in en):
            raise SystemExit(f"overrides.yaml: non-string English answer in {en!r} (quote numbers)")
    return ov


def stem(w):
    w = w.replace("our", "or")
    for suf in ("ing", "ed", "es", "s"):
        if w.endswith(suf) and len(w) > len(suf) + 2:
            return w[: -len(suf)]
    return w


def toks(s):
    raw = re.findall(r"[a-z]+", s.lower())
    return {stem(w) for w in raw if w not in STOP} or {stem(w) for w in raw}


def slug(s):
    s = s.lower().replace("ĳ", "ij")
    return re.sub(r"[^a-z0-9]+", "-", s).strip("-")


# ---------- kaikki ----------

def load_kaikki(keys):
    idx = defaultdict(list)
    wanted = set(keys) | {k.lower() for k in keys}
    with (RAW / "kaikki-dutch.jsonl").open(encoding="utf-8") as f:
        for line in f:
            if '"word": "' not in line:
                continue
            d = json.loads(line)
            if d.get("word") in wanted:
                idx[d["word"]].append(d)
    return idx


FORM_OF = re.compile(
    r"(inflection|plural|diminutive|alternative|obsolete|superseded|comparative|superlative|genitive|participle|"
    r"(first|second|third)-person|(past|present)( tense| indicative| subjunctive)?)\b.*\bof\b"
)


def real_senses(entry, allow_form_of=False):
    out = []
    for s in entry.get("senses", []):
        tags = set(s.get("tags", []))
        if not s.get("glosses"):
            continue
        g = s["glosses"][0]
        if allow_form_of:
            # "unstressed form of wij (“we”)" -> use the quoted translation
            m = re.search(r"“([^”]+)”", g)
            if m and not re.match(r"(inflection|plural|diminutive)", g):
                out.append({**s, "glosses": [m.group(1)]})
            continue
        if tags & BAD_SENSE_TAGS or FORM_OF.match(g):
            continue
        out.append(s)
    return out


# A gloss is often a definition ("hand of a human / other simian or other animal"), not a translation.
# Qualifiers after these words are cut off ("hand of a human" -> "hand").
TRUNC = re.compile(
    r"\b(?:of (?:a|an|the|one's|something)|that|who|which|especially|usually|by extension|regardless|"
    r"belonging to|relating to|where|when|such as)\b"
)
LONGCUT = re.compile(r"\b(?:at|for|of|in|that|who|which|with|from|by|where|when)\b")
DROP_START = re.compile(r"^(other|any|physical|arousing)\b")
# fragments left over when a definition is split at commas
JUNK = re.compile(
    r"^(or|and|e\.g\.|etc|also|as|notably|traditionally|almost|indicates|not|being|having|causing|forms|short for|"
    r"comparable|similar|either|especially|particularly|act or|type of|variety of|kind of|fruit of|dish of)\b"
)
DROP_ANYWHERE = re.compile(r"\b(pronoun|person|usage|used|synonym)\b")


def pieces(gloss, book=frozenset(), strict=True):
    """Short accepted answers from one gloss. In strict mode a piece that needed cutting is only kept if the
    shortened head shares a word with the book's translation ("hand of a human" -> hand, but
    "part of a church building" is not turned into "part")."""
    g = re.sub(r"\([^)]*\)", "", gloss)
    out = []
    for p in re.split(r"[;,/]", g):
        p = re.sub(r"[()“”\"]", "", p)
        p = re.sub(r"\s+", " ", p).strip().strip(".:").lower()
        p = re.sub(r"^(a|an|the) ", "", p)
        if not p or DROP_START.match(p) or DROP_ANYWHERE.search(p):
            continue
        head = TRUNC.split(p)[0].strip()
        if head != p:
            if not head or (strict and not (toks(head) & book)):
                continue
            p = head
        if len(p.split()) > 5:
            p = LONGCUT.split(p)[0].strip()
        if p and len(p.split()) <= 5:
            out.append(p)
    return out


def gender_of(entry):
    exp = " ".join(t.get("expansion", "") for t in entry.get("head_templates", []))
    head = re.sub(r"\(.*?\)", "", exp)
    g = set()
    if re.search(r"\bn\b", head):
        g.add("het")
    if re.search(r"\b[mfc]\b", head):
        g.add("de")
    return g


def pick_entry(cands, pos_hint, book_en, allow_form_of=False):
    """Pick the kaikki entry whose senses overlap most with the book translation."""
    book = toks(book_en)
    best, best_score = None, -1
    for e in cands:
        if pos_hint and e.get("pos") != pos_hint:
            continue
        senses = real_senses(e, allow_form_of)
        if not senses:
            continue
        score = sum(len(toks(" ".join(s["glosses"])) & book) for s in senses)
        if score > best_score:
            best, best_score = e, score
    return best, best_score


def choose_glosses(entry, book_en, cap=4, allow_form_of=False):
    book = toks(book_en)
    for strict in (True, False):
        scored = []
        for i, s in enumerate(real_senses(entry, allow_form_of)):
            ps = pieces(s["glosses"][0], book, strict)
            if not ps:
                continue
            score = len(toks(s["glosses"][0]) & book)
            scored.append((-score, i, ps))
        scored.sort(key=lambda x: (x[0], x[1]))
        out = []
        for neg, _, ps in scored:
            if out and neg == 0:
                break  # only keep extra senses that overlap with the book
            ps = sorted(ps, key=lambda p: -len(toks(p) & book))
            for p in ps:
                if p not in out:
                    out.append(p)
        if out:
            # keep pieces that match the book's meaning, plus short plain synonyms; drop definition fragments
            match = [p for p in out if toks(p) & book]
            extra = [p for p in out if p not in match and len(p.split()) <= 2 and not JUNK.match(p)]
            final = (match + extra) or out
            return final[:cap], (-1 if match else 0)
    return [], 0


# ---------- verbs ----------

def pick_form(forms, want, exclude=()):
    for f in forms:
        tags = set(f.get("tags", []))
        if f.get("source") != "conjugation" or tags & SKIP_FORM_TAGS or tags & set(exclude):
            continue
        if want <= tags:
            if "subordinate-clause" in tags and "main-clause" not in tags and any("main-clause" in set(g.get("tags", [])) for g in forms):
                continue
            return f["form"]
    return None


def conjugation(entry):
    forms = entry.get("forms", [])
    res = {}
    for tense in ("present", "past"):
        slots = {
            "ik": pick_form(forms, {tense, "first-person", "singular"}, {"formal"}),
            "jij": pick_form(forms, {tense, "second-person", "singular"}, {"formal"}),
            "u": pick_form(forms, {tense, "second-person", "singular", "formal"}),
            "hij/zij/het": pick_form(forms, {tense, "third-person", "singular"}),
            "wij": pick_form(forms, {tense, "plural"}, {"first-person", "second-person", "third-person"}),
        }
        slots["jullie"] = slots["wij"]
        slots["zij"] = slots["wij"]
        if any(v is None for v in slots.values()):
            return None
        res[tense] = slots
    part = None
    for f in forms:
        t = set(f.get("tags", []))
        if {"participle", "past"} <= t and "present" not in t:
            part = f["form"]
            break
    aux = ["hebben"]
    for t in entry.get("inflection_templates", []):
        a = t.get("args", {}).get("aux")
        if a:
            aux = [x for x in re.split(r"[,/ ]+", a) if x in ("hebben", "zijn")] or aux
            break
    if not part:
        return None
    res["perfect"] = {"aux": aux, "participle": part}
    return res


# ---------- Tatoeba examples ----------

# Sentences with these tags are not used as word examples (proverbs/idioms/quotes read oddly out of context,
# "@check translation" means the translation is in doubt).
EXAMPLE_EXCLUDE_TAGS = {
    "proverb", "spreekword", "spreekwoord", "proverbial phrase", "idiom", "idiomatic expression", "quote",
    "@check translation",
}
TAGS = {}


def load_tags():
    tags = defaultdict(set)
    f = RAW / "nld_tags.tsv"
    if f.exists():
        for line in f.read_text(encoding="utf-8").splitlines():
            parts = line.split("\t")
            if len(parts) >= 2 and parts[0].isdigit():
                tags[int(parts[0])].add(parts[1].strip().lower())
    return tags


def sentence_rank(i, n_words):
    """Lower is better: Dutch (NL) over untagged over Flemish, reviewed ("OK") first, then close to 7 words."""
    t = TAGS.get(i, ())
    dialect = 0 if "dutch - netherlands" in t else (2 if "dutch - belgium" in t else 1)
    return (dialect, 0 if "ok" in t else 1, abs(n_words - 7), i)


def load_tatoeba():
    TAGS.update(load_tags())
    nld = {}
    with (RAW / "nld_sentences.tsv").open(encoding="utf-8") as f:
        for line in f:
            i, _, text = line.rstrip("\n").split("\t")
            nld[int(i)] = text
    links = defaultdict(list)
    with (RAW / "nld-eng_links.tsv").open(encoding="utf-8") as f:
        for line in f:
            a, b = line.split()
            if int(a) in nld:
                links[int(a)].append(int(b))
    need = {b for v in links.values() for b in v}
    eng = {}
    with (RAW / "eng_sentences.tsv").open(encoding="utf-8") as f:
        for line in f:
            i, _, text = line.rstrip("\n").split("\t")
            if int(i) in need:
                eng[int(i)] = text
    inv = defaultdict(list)
    for i in links:
        if not any(b in eng for b in links[i]):
            continue
        if TAGS.get(i, set()) & EXAMPLE_EXCLUDE_TAGS:
            continue
        words = re.findall(r"[\w’']+", nld[i].lower())
        if 4 <= len(words) <= 12 and nld[i][-1] in ".?!":
            for w in set(words):
                inv[w].append(i)
    return nld, links, eng, inv


def split_verb_matches(tokens, words):
    """Separable verb in a main clause ("schrijf ... in"): the verb comes first and the particle ends the sentence.
    Without this, "In het Esperanto schrijven we ..." would match "schrijven in"."""
    if words[-1] != tokens[-1]:
        return False
    pos = -1
    for t in tokens[:-1]:
        try:
            pos = words.index(t, pos + 1)
        except ValueError:
            return False
    return pos < len(words) - 1


def find_example(forms, nld, links, eng, inv):
    """forms: list of token-lists; a sentence matches if it has all tokens of any form."""
    best = None
    for tokens in forms:
        cand = set(inv.get(tokens[0], ()))
        for t in tokens[1:]:
            cand &= set(inv.get(t, ()))
        for i in cand:
            words = re.findall(r"[\w’']+", nld[i].lower())
            if len(tokens) > 1 and not split_verb_matches(tokens, words):
                continue
            n = len(words)
            score = sentence_rank(i, n)
            if best is None or score < best[0]:
                best = (score, i)
    if not best:
        return None
    i = best[1]
    e = next(eng[b] for b in links[i] if b in eng)
    return {"nl": nld[i], "en": e, "src": f"tatoeba:{i}"}


def entry_forms(entry, key, is_verb, conj):
    out = {tuple(key.lower().split())}
    ok_tags = {"plural", "diminutive", "comparative", "superlative", "inflected", "participle"}
    if entry.get("pos") in ("noun", "adj", "verb"):
        for f in entry.get("forms", []):
            t = set(f.get("tags", []))
            if t & {"table-tags", "inflection-template", "class", "archaic"} or not (t & ok_tags):
                continue
            if re.fullmatch(r"[\w’' -]+", f["form"]):
                out.add(tuple(f["form"].lower().split()))
    if conj:
        for tense in ("present", "past"):
            for v in conj[tense].values():
                out.add(tuple(v.lower().split()))
        out.add(tuple(conj["perfect"]["participle"].lower().split()))
    return [list(x) for x in out if x]


def book_aux(text_dir):
    """Auxiliary per irregular verb from the book's table, only where it explicitly marks zijn ('zijn gevallen', '(zijn) gereden');
    an unmarked verb is not evidence for hebben."""
    out = {}
    for n in (283, 284, 285):
        f = Path(text_dir) / f"p{n:03d}.txt"
        if not f.exists():
            continue
        for line in f.read_text(encoding="utf-8").splitlines():
            cols = re.split(r"\s{2,}", line.strip())
            if len(cols) < 3 or not re.fullmatch(r"[a-zëïéè]+", cols[0]):
                continue
            part = cols[2]
            if re.match(r"\((zijn|is)\)", part):
                out[cols[0]] = ["hebben", "zijn"]
            elif re.match(r"(zijn|is) ", part):
                out[cols[0]] = ["zijn"]
    return out


def main():
    aux_table = book_aux(Path(sys.argv[1]) if len(sys.argv) > 1 else "/home/eric/code/nederlands-leren/data/book/text")
    rows = list(csv.DictReader((PRIV / "glossary.csv").open(encoding="utf-8")))
    ov = load_overrides()
    ov_entries = ov.get("entries", {}) or {}
    skip = set(ov.get("skip", []) or [])

    # extra everyday verbs beyond the course glossary (scripts/extra_words.yaml); our own English glosses, marked common
    extra = (yaml.safe_load((Path(__file__).parent / "extra_words.yaml").read_text(encoding="utf-8")) or {}).get("verbs", [])
    for w in extra:
        rows.append({"nl": w["nl"], "article": "", "tier": "1", "is_phrase": "0", "reflexive": "0", "book_en": w["en"][0], "flags": ""})
        ov_entries.setdefault(w["nl"], {}).update({"en": w["en"], "pos": "verb", **({"aux": w["aux"]} if w.get("aux") else {})})

    # "wassen, (zich)" only repeats the "zich wassen" row
    singles = [r for r in rows if r["is_phrase"] == "0" and r["flags"] != "dup-reflexive"]
    phrases = [r for r in rows if r["is_phrase"] == "1"]

    def lookup_key(r):
        nl = r["nl"].split(",")[0]
        nl = re.sub(r"\(.*?\)", "", nl).strip()
        words = nl.split()
        if words and words[0] == "zich":
            return words[1] if len(words) > 1 else nl
        return nl

    keys = {lookup_key(r) for r in singles}
    print(f"{len(singles)} single-word entries, {len(phrases)} phrases; loading kaikki ...", flush=True)
    kk = load_kaikki(keys)
    print("loading tatoeba ...", flush=True)
    nld, links, eng, inv = load_tatoeba()

    items, review = [], defaultdict(list)
    used_ids = set()
    for r in singles:
        nl, art = r["nl"], r["article"]
        ovk = ov_entries.get(f"{nl}|{art}") or ov_entries.get(nl) or {}
        if nl in skip or ovk.get("skip"):
            review["skipped"].append(nl)
            continue
        key = lookup_key(r)
        reflexive = r["reflexive"] == "1"
        cands = kk.get(key) or kk.get(key.lower()) or []
        pos_hint = "noun" if art else ("verb" if reflexive or r["book_en"].lower().startswith("to ") else None)
        entry, score = pick_entry(cands, pos_hint, r["book_en"])
        if entry is None and pos_hint:
            entry, score = pick_entry(cands, None, r["book_en"])
        form_of = False
        if entry is None:
            entry, score = pick_entry(cands, pos_hint, r["book_en"], True) if pos_hint else (None, 0)
            if entry is None:
                entry, score = pick_entry(cands, None, r["book_en"], True)
            form_of = entry is not None
        pos = ovk.get("pos") or (entry["pos"] if entry else (pos_hint or "other"))
        if art:
            pos = "noun"

        en, gscore = ([], 0)
        if entry:
            en, gscore = choose_glosses(entry, r["book_en"], allow_form_of=form_of)
        if ovk.get("en"):
            en = ovk["en"]
        elif not en:
            review["no-translation"].append(f"{art} {nl} (book: {r['book_en']})")
            continue
        elif gscore == 0 and not ovk.get("en"):
            review["low-overlap"].append(f"{art} {nl}: picked {en} | book: {r['book_en']}")

        article = ovk.get("article", art) or None
        if entry and art and entry["pos"] == "noun":
            g = gender_of(entry)
            if len(g) == 2:
                article = "de/het"
            elif g and art not in g:
                review["article-mismatch"].append(f"{nl}: book {art}, wiktionary {sorted(g)}")

        conj = None
        if pos == "verb" and entry and not reflexive:
            conj = conjugation(entry)
            if conj is None:
                review["no-conjugation"].append(nl)
            else:
                want = ovk.get("aux") or aux_table.get(nl)
                if want and want != conj["perfect"]["aux"]:
                    review["aux-corrected"].append(f"{nl}: wiktionary {conj['perfect']['aux']} -> {want}")
                    conj["perfect"]["aux"] = want

        ex = ovk.get("example")
        if not ex and entry:
            ex = find_example(entry_forms(entry, key, pos == "verb", conj), nld, links, eng, inv)
            if not ex:
                for s in entry.get("senses", []):
                    for e in s.get("examples", []):
                        if e.get("text") and e.get("english"):
                            ex = {"nl": e["text"], "en": e["english"], "src": "wiktionary"}
                            break
                    if ex:
                        break
        if not ex:
            review["no-example"].append(nl)

        nl = re.sub(r",\s*\(het -\)$", "", nl)  # superlatives are printed "best, (het -)" in the glossary
        base = slug(nl) or "x"
        iid = base
        n = 2
        while iid in used_ids:
            iid = f"{base}-{n}"
            n += 1
        used_ids.add(iid)
        item = {"id": iid, "nl": nl, "pos": pos, "en": en, "common": r["tier"] in ("1", "2")}
        if article:
            item["article"] = article
        if ex:
            item["example"] = ex
        if conj:
            item["conj"] = conj
        items.append(item)

    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(items, ensure_ascii=False, indent=1), encoding="utf-8")

    with (PRIV / "phrase_candidates.csv").open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(phrases)

    lines = ["# Vocab build review\n"]
    for k, v in review.items():
        lines.append(f"\n## {k} ({len(v)})\n")
        lines += [f"- {x}" for x in v]
    (PRIV / "review.md").write_text("\n".join(lines) + "\n", encoding="utf-8")

    print(f"wrote {len(items)} items -> {OUT}")
    print("verbs with conjugation:", sum(1 for i in items if "conj" in i), "of", sum(1 for i in items if i["pos"] == "verb"))
    for k, v in review.items():
        print(f"  {k}: {len(v)}")
    print("see data/private/review.md")


if __name__ == "__main__":
    sys.exit(main())
