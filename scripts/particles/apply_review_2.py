#!/usr/bin/env python3
"""One-off: add gold rows for thin functions (labeled by Claude, not yet reviewed) and re-stratify train/test by function.

Rule: functions with 1-2 rows go entirely to train (too few to evaluate on); otherwise ~35% of rows (at least 1) go to test,
chosen by a hash of the row id so the choice does not depend on row order.
"""
import csv
import hashlib
import json
from collections import defaultdict
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent.parent
D = ROOT / "content" / "particles"

NEW = [
 ("cv:2287:eigenlijk", "eigenlijk.hedge", "high", "", "'eigenlijk niks' = not really anything; tones down the lack."),
 ("cv:30450:eigenlijk", "eigenlijk.hedge", "medium", "Could be reveal.", "'eigenlijk niet' = not really: softens the negative."),
 ("tatoeba:12340383:eigenlijk", "eigenlijk.hedge", "high", "", "Softens a refusal: I don't really want to talk about this."),
 ("tatoeba:9087009:eigenlijk", "eigenlijk.hedge", "medium", "Could be reveal (correcting an assumption).", "'eigenlijk geen' = not really any."),
 ("tatoeba:12250747:eigenlijk", "eigenlijk.hedge", "high", "", "Softened statement of a lack: I don't really read newspapers."),
 ("cv:33835:eigenlijk", "eigenlijk.hedge", "high", "", "Softened negative: I can't really imagine that."),
 ("tatoeba:399367:eigenlijk", "eigenlijk.hedge", "high", "", "'Eigenlijk moet ik ..., maar' = really I should, but."),
 ("tatoeba:11085446:eigenlijk", "eigenlijk.reveal", "high", "", "Contrary to expectation: this actually doesn't taste bad."),
 ("tatoeba:1928596:toch", "toch.urge", "high", "", "Urges: do come and visit us."),
 ("tatoeba:12394800:toch", "toch.urge", "high", "", "Pleads: please be nice to him."),
 ("tatoeba:818484:toch", "toch.urge", "high", "", "Urges: go to the doctor already."),
 ("cv:39914:toch", "toch.urge", "medium", "Together with 'eens'; formal.", "Urges: let us finally discuss this seriously."),
 ("cv:8348:toch", "toch.surely_obvious", "high", "", "Exasperated protest: that's really too much."),
 ("cv:8937:toch", "toch.surely_obvious", "high", "", "Protest: that can't be a coincidence."),
 ("tatoeba:380274:toch", "toch.confirm_tag", "high", "", "Tag 'toch?': seeks agreement."),
 ("tatoeba:9642509:toch", "toch.confirm_tag", "high", "", "Tag 'toch?': seeks confirmation."),
 ("tatoeba:1510528:toch", "toch.confirm_tag", "high", "", "Tag after a negative statement: expects 'no'."),
 ("tatoeba:10074671:eens", "eens.not_even", "high", "", "'niet eens' = not even."),
 ("tatoeba:7526671:eens", "eens.not_even", "high", "", "'niet eens' = not even."),
 ("cv:22728:eens", "eens.not_even", "high", "", "'niet eens meer' = not even any more."),
 ("tatoeba:10734947:eens", "eens.not_even", "high", "", "'niet eens' = not even (in a question)."),
 ("cv:30960:eens", "eens.agree", "high", "", "'niet eens zijn met' = to disagree."),
 ("tatoeba:14116686:gewoon", "gewoon.ordinary", "high", "", "'heel gewoon' = quite normal."),
 ("tatoeba:3550352:gewoon", "gewoon.ordinary", "high", "", "'heel gewoon' = quite normal."),
 ("tatoeba:3716382:gewoon", "gewoon.ordinary", "high", "", "'het gewoon zijn om' = to be accustomed to."),
 ("tatoeba:818245:gewoon", "gewoon.ordinary", "high", "", "'gewoon zijn om' = to be used to."),
 ("tatoeba:7976386:gewoon", "gewoon.just_simply", "high", "", "'gewoon om' = just to be sure."),
 ("tatoeba:6878760:gewoon", "gewoon.just_simply", "medium", "Could be plainly_really.", "'gewoon een misverstand' = merely a misunderstanding."),
 ("cv:25353:gewoon", "gewoon.plainly_really", "medium", "Could be just_simply.", "Blunt: it is simply about commercial interests."),
 ("tatoeba:6053537:hoor", "hoor.protest_correct", "high", "", "Corrects: Tom did not say that."),
 ("tatoeba:12347747:hoor", "hoor.warn_remind", "medium", "Playful nudge.", "Nudges: the trash won't take itself out."),
 ("tatoeba:11747606:hoor", "hoor.warn_remind", "high", "", "Warns: you really don't want to do this."),
 ("cv:41996:hoor", "hoor.protest_correct", "medium", "Defensive tone is a guess.", "Defends: I can't make more of it than this."),
 ("tatoeba:6015621:hoor", "hoor.assert_reassure", "high", "", "Reassures: no need for Tom to apologise."),
 ("tatoeba:6031535:hoor", "hoor.assert_reassure", "high", "", "Reassures: you needn't say what you don't want to."),
 ("tatoeba:4491457:hoor", "hoor.assert_reassure", "high", "", "Reassures: don't worry."),
 ("tatoeba:10732787:maar", "maar.if_only", "high", "", "Wish: if only I could do more."),
 ("tatoeba:10677374:maar", "maar.if_only", "high", "", "Wish: if only I could write songs like that."),
 ("tatoeba:9397920:maar", "maar.if_only", "high", "", "Wish: if only I could speak English."),
 ("tatoeba:12853992:maar", "maar.if_only", "medium", "'als ... maar' = as long as.", "'Als ... maar' = as long as (my hair looks good)."),
 ("tatoeba:6036549:maar", "maar.but", "high", "", "Conjunction 'but' without a comma."),
 ("tatoeba:716572:maar", "maar.but", "high", "", "Conjunction 'but' without a comma."),
 ("tatoeba:12301031:maar", "maar.but", "high", "", "Conjunction 'but' (I'm sorry, but ...)."),
 ("tatoeba:9327894:maar", "maar.resigned", "high", "", "'Laat ze maar' = let them (I don't mind)."),
 ("cv:44615:maar", "maar.resigned", "medium", "Rhetorical 'dan maar'.", "'dan maar' = should we then just give up on targets?"),
 ("tatoeba:8449553:maar", "maar.go_ahead", "medium", "Speaker-directed 'let me ...'.", "Casual directive: just let me do the talking."),
 ("tatoeba:3249965:maar", "maar.go_ahead", "medium", "Could be resigned.", "Casual order: just leave me alone."),
 ("tatoeba:4234340:maar", "maar.only_small", "high", "", "'maar zeventig kilo' = only seventy kilos."),
]


def main():
    pool = {}
    for line in (ROOT / "data/private/particle_pool.jsonl").read_text(encoding="utf-8").splitlines():
        r = json.loads(line)
        pool[r["id"]] = r
    inv = yaml.safe_load((D / "inventory.yaml").read_text(encoding="utf-8"))
    valid = {f["id"] for p in inv.values() for f in p["functions"]}
    rows = list(csv.DictReader((D / "gold.csv").open(encoding="utf-8-sig")))
    have = {r["id"] for r in rows}
    for rid, fn, conf, why, note in NEW:
        assert rid in pool, rid
        assert fn in valid, fn
        assert rid not in have, rid
        b = pool[rid]
        rows.append({"id": rid, "particle": b["particle"], "sentence": b["text"], "translation": b["translation"] or "",
                     "function": fn, "note": note, "confidence": conf, "why_unsure": why, "split": "", "source": b["src"],
                     "review": "new (not yet reviewed)", "quality_note": "", "reviewer_correction": ""})
    by = defaultdict(list)
    for r in rows:
        by[r["function"]].append(r)
    for fn, rs in by.items():
        rs.sort(key=lambda r: hashlib.md5(r["id"].encode()).hexdigest())
        n_test = 0 if len(rs) <= 2 else max(1, round(0.35 * len(rs)))
        for i, r in enumerate(rs):
            r["split"] = "test" if i < n_test else "train"
    cols = list(rows[0].keys())
    with (D / "gold.csv").open("w", newline="", encoding="utf-8-sig") as f:
        w = csv.DictWriter(f, fieldnames=cols)
        w.writeheader()
        w.writerows(rows)
    from collections import Counter
    c = Counter(r["split"] for r in rows)
    missing_train = [fn for fn in valid if not fn.endswith(".other") and not any(r["split"] == "train" for r in by.get(fn, []))]
    print(f"gold: {len(rows)} rows | split {dict(c)} | review {dict(Counter(r['review'] for r in rows))}")
    print("functions with no train row at all:", missing_train)
    print("functions with no test row:", sorted(fn for fn in valid if not fn.endswith('.other') and not any(r['split'] == 'test' for r in by.get(fn, []))))


if __name__ == "__main__":
    main()
