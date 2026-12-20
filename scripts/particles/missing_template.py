#!/usr/bin/env python3
"""Write content/particles/gold_missing_for_review.csv: candidate rows for functions that had no test row.

Corpus rows are looked up by id (Tatoeba / Common Voice). Rows with source 'claude-written' are invented examples, used only
where the corpora have nothing; they need a native speaker's check for naturalness.
"""
import csv
import sys
from collections import defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import build_vocab as bv  # noqa: E402

D = bv.ROOT / "content" / "particles"
H, M = "high", "medium"

# (source id or None, particle, function, confidence, why_unsure, note, sentence/translation for claude-written)
ROWS = [
 ("tatoeba:10731696", "eens", "eens.again", H, "", "'nog eens' = once more."),
 ("tatoeba:1473529", "eens", "eens.again", H, "", "'nog eens doen' = do it again."),
 ("tatoeba:8405591", "eens", "eens.again", H, "", "'nog eens te doen' = to do that again."),
 ("cv:29012", "eens", "eens.again", M, "'nog eens goed' = once more, properly.", "'nog eens' = once more (look at it again)."),
 ("tatoeba:4212064", "eens", "eens.again", H, "", "'bekeek haar nog eens' = looked at her once more."),
 ("tatoeba:613226", "even", "even.equal", H, "", "even + adjective + als = as tall as."),
 ("tatoeba:690761", "even", "even.equal", H, "", "'even oud als' = as old as."),
 ("tatoeba:2110926", "even", "even.equal", H, "", "'even snel als' = as fast as."),
 ("tatoeba:709709", "even", "even.equal", H, "", "'even hoog als' = as high as."),
 ("tatoeba:11900342", "even", "even.equal", H, "", "'even zwaar als' = as heavy as."),
 ("cv:1836", "nou", "nou.emphasis", H, "", "'nou juist' = precisely."),
 ("tatoeba:11515861", "nou", "nou.emphasis", H, "", "'nou net' = precisely."),
 ("tatoeba:9735266", "nou", "nou.emphasis", H, "", "'nou juist' = precisely (that is the fun)."),
 ("cv:8002", "nou", "nou.emphasis", H, "Already in gold under a different row id? check", "'nou net' = precisely."),
 ("tatoeba:3633283", "nou", "nou.impatient", M, "Coaxing rather than impatient.", "'Ga nou maar' = come on, just go to bed."),
 ("tatoeba:3568682", "nou", "nou.impatient", M, "Coaxing.", "'geef het nou maar' = come on, just give it here."),
 ("tatoeba:11167057", "nou", "nou.nou_ja", H, "", "'Nou ja' = oh well."),
 ("cv:44162", "nou", "nou.nou_ja", H, "", "'Nou ja' = oh well / well."),
 ("tatoeba:9227253", "nou", "nou.nou_ja", H, "", "'Nou ja' = well (I wouldn't say that)."),
 ("tatoeba:4914452", "nou", "nou.nou_ja", H, "", "'Nou ja,' = well, as I said."),
 ("cv:44163", "nou", "nou.nou_ja", M, "Rhetorical question after.", "'Nou ja' = oh well."),
 ("tatoeba:4782229", "wel", "wel.moderate_concession", H, "", "'best wel' = pretty / quite."),
 ("tatoeba:11515179", "wel", "wel.moderate_concession", H, "", "'best wel' = rather."),
 ("tatoeba:8435514", "wel", "wel.moderate_concession", M, "Could be reassure_suppose.", "'wel leuk gevonden' = would have quite liked."),
 ("tatoeba:12799308", "wel", "wel.moderate_concession", M, "Contrast with 'but' could make it stressed wél (contrast).", "'wel leuk' = do quite like."),
 ("tatoeba:8402258", "wel", "wel.of_wel_tag", H, "", "Tag after a negative statement."),
 ("tatoeba:4516263", "wel", "wel.of_wel_tag", H, "", "Tag after a negative statement."),
 ("tatoeba:10647920", "wel", "wel.of_wel_tag", H, "", "Tag after a negative statement."),
 ("tatoeba:997065", "wel", "wel.of_wel_tag", H, "", "Tag after a negative statement."),
 ("tatoeba:8434840", "wel", "wel.of_wel_tag", H, "", "Tag after a negative statement (with 'toch niet toevallig')."),
 ("tatoeba:8538033", "wel", "wel.would_like", H, "", "'zou wel ... willen' = I'd like a Toyota."),
 ("cv:37474", "wel", "wel.would_like", H, "", "'zou ... wel graag willen' = I'd like to know."),
 ("tatoeba:1255341", "wel", "wel.would_like", H, "", "'zou wel eens willen weten' = I'd like to know."),
 ("cv:37702", "wel", "wel.would_like", H, "", "'zou nu wel eens ... willen zien' = I'd like to see."),
 ("tatoeba:9709658", "wel", "wel.would_like", M, "Sarcastic 'you wish'.", "'Dat zou je wel willen' = you wish (you'd like that)."),
 ("tatoeba:9131734", "hè", "hè.huh_what", H, "", "Standalone 'Hè?' = huh?"),
 ("tatoeba:8228564", "hè", "hè.relief_annoyance", H, "", "'Hè, wat irritant!' = ugh, how annoying."),
 # invented where the corpora have nothing; needs a native speaker's check
 (None, "nou", "nou.now_temporal", M, "Invented; check naturalness.", "Sentence-initial 'Nou' + verb inversion = now.", ("Nou zijn we te laat!", "Now we're late!")),
 (None, "nou", "nou.now_temporal", M, "Invented; check naturalness.", "'Nou' + inversion = now (things have changed).", ("Nou gaat het echt regenen.", "Now it's really going to rain.")),
 (None, "nou", "nou.now_temporal", M, "Invented; check naturalness.", "'tot nou toe' = until now.", ("Tot nou toe is alles goed gegaan.", "Until now everything has gone well.")),
 (None, "nou", "nou.now_temporal", M, "Invented; check naturalness.", "Colloquial 'nou' = nu.", ("Ik ga nou weg.", "I'm leaving now.")),
 (None, "hè", "hè.huh_what", M, "Invented; check naturalness.", "'Hè?' = huh? asking for repetition.", ("Hè? Wat zei je?", "Huh? What did you say?")),
 (None, "hè", "hè.huh_what", M, "Invented; check naturalness.", "'Hè?' = huh? surprise.", ("Hè? Dat meen je niet!", "Huh? You can't be serious!")),
 (None, "hè", "hè.relief_annoyance", M, "Invented; check naturalness.", "'Hè,' = sigh of relief.", ("Hè, eindelijk even rust.", "Phew, finally some peace.")),
 (None, "hè", "hè.relief_annoyance", M, "Invented; check naturalness.", "'Hè hè' = at last.", ("Hè hè, daar ben je eindelijk!", "Finally, there you are!")),
 (None, "hè", "hè.relief_annoyance", M, "Invented; check naturalness.", "'Hè,' = annoyance.", ("Hè, wat vervelend nou!", "Ugh, how annoying!")),
]


def main():
    gold = {r["id"] for r in csv.DictReader((D / "gold.csv").open(encoding="utf-8-sig"))}
    nld = {}
    for line in open(bv.RAW / "nld_sentences.tsv", encoding="utf-8"):
        i, _, t = line.rstrip("\n").split("\t")
        nld[f"tatoeba:{i}"] = t
    cv = {f"cv:{n}": l.strip() for n, l in enumerate(open(bv.RAW / "cv_sentence_collector.txt", encoding="utf-8"), 1)}
    links = defaultdict(list)
    for line in open(bv.RAW / "nld-eng_links.tsv"):
        a, b = line.split()
        links[f"tatoeba:{a}"].append(b)
    eng = {}
    for line in open(bv.RAW / "eng_sentences.tsv", encoding="utf-8"):
        i, _, t = line.rstrip("\n").split("\t")
        eng[i] = t

    out, n_claude = [], 0
    for row in ROWS:
        sid, particle, fn, conf, why, note = row[:6]
        if sid is None:
            n_claude += 1
            sentence, translation = row[6]
            rid, source, status = f"claude:{n_claude}:{particle}", "claude-written", "claude-written (check naturalness)"
        else:
            sentence = nld.get(sid) or cv[sid]
            translation = next((eng[b] for b in links.get(sid, []) if b in eng), "")
            rid, source, status = f"{sid}:{particle}", sid, "candidate (corpus sentence, labeled by Claude)"
            if rid in gold:
                continue
        out.append({"id": rid, "particle": particle, "sentence": sentence, "translation": translation, "function": fn, "note": note,
                    "confidence": conf, "why_unsure": why, "source": source, "status": status, "reviewer_correction": ""})
    cols = list(out[0].keys())
    path = D / "gold_missing_for_review.csv"
    with path.open("w", newline="", encoding="utf-8-sig") as f:
        w = csv.DictWriter(f, fieldnames=cols)
        w.writeheader()
        w.writerows(out)
    from collections import Counter
    print(len(out), "rows ->", path)
    print(dict(Counter(r["function"] for r in out)))


if __name__ == "__main__":
    main()
