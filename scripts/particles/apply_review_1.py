#!/usr/bin/env python3
"""One-off: apply the first human review (content/particles/*_reviewed.csv) to inventory.yaml and gold.csv.

The review notes are free text, so the edits are written out by hand below. The *_reviewed.csv files are kept untouched
as the record of the review. After this, inventory.yaml and gold.csv are the source of truth.
"""
import csv
import json
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent.parent
D = ROOT / "content" / "particles"

# function id -> fields to replace
INV_PATCH = {
    "even.softener": dict(
        description="A speech-act softener: makes a request, imperative, refusal, first-person announcement or discourse signpost "
                    "(\"Ik wijs nog even op ...\") sound light and unimposing. The speaker is not literally measuring time. "
                    "Not used for third-person narration of a brief event (that is even.short_time).",
        cues="imperatives and polite questions (kun je ... even, mag ik ... even, wacht even); first-person announcements "
             "(ik ga even ..., nu moet ik even ...); refusals (nu even niet); speaker signposting (ik wijs nog even op ..., "
             "ik wil nog even ... onderstrepen)",
        why_unsure=""),
    "even.short_time": dict(
        description="Temporal adverb: for a short while; answers 'how long?'. It can be stressed or degree-modified, and it also covers "
                    "third-person narration of a brief event ('kwam even gedag zeggen'). The modal particle 'even' cannot take 'heel'. "
                    "Discourse 'nog even' ('nog even iets over ...') belongs to even.softener.",
        cues="heel even, maar even, voor even, even later, nog even wachten/blijven; third-person past narration of a brief event",
        why_unsure=""),
    "eens.impatient": dict(
        cues="toch/nou + eens + imperative or complaint; eindelijk eens in complaints and wishes ('hopelijk zien we dat nu eindelijk eens in'); "
             "prohibitive or pointed imperatives without toch/nou ('Stop eens', 'Hou eens op', 'Concentreer u eens op ...')",
        why_unsure="The boundary with invite_soften depends on register and context."),
    "eens.ever_sometime": dict(
        label="Once / formerly / ever / sometime",
        description="At an unspecified time: once (upon a time), formerly ('zoals ik eens was'), ever ('ooit al eens'), sometime. "
                    "Convention: in 'wel eens' the word 'wel' is tagged wel.set_phrase and 'eens' is tagged eens.ever_sometime.",
        why_unsure=""),
    "eens.again": dict(cues="nog eens"),
    "maar.go_ahead": dict(
        description="Hearer-directed: permission, encouragement, a casual order ('Doe me maar een biertje') or a challenge "
                    "('Geef het maar toe', 'Laat het geld maar komen'). The speaker lets or urges the listener to just do it.",
        why_unsure=""),
    "maar.resigned": dict(
        description="Speaker-directed: the speaker settles for a default or second-best, or stops resisting: 'dan ... maar', 'wij gaan maar', "
                    "'laten we maar ...', 'laat ze maar kletsen', 'laat maar'. Boundary with go_ahead: go_ahead is directed at the hearer "
                    "(permission, encouragement, order, challenge); resigned is the speaker's own acceptance.",
        why_unsure=""),
    "maar.if_only": dict(
        cues="(was/had) ... maar (past-tense wish); als ... maar ('Als hij maar op tijd komt!'); often with nou/toch"),
    "toch.urge": dict(
        cues="imperative + toch, often with eens (toch eens) or negated (toch niet): wees toch niet zo ..., kom toch, laat ons toch niet ..."),
    "toch.confirm_tag": dict(
        description="Seeks confirmation of the speaker's assumed polarity, which can be positive or negative ('Zij hebben toch geen zoon?' "
                    "expects 'no, they don't'). At the end ('..., toch?') or inside a question.",
        english="right? / isn't it? / don't they?"),
    "toch.surely_obvious": dict(
        description="Rhetorical protest or pushing back: the speaker appeals to what should be obvious or shared and cannot believe otherwise. "
                    "Boundary: an epistemic check is confirm_tag; a rhetorical protest is surely_obvious. Positive reminders and objections "
                    "('Dat weet je toch!') belong here too.",
        cues="negative rhetorical question or protest: dat kan toch niet, u denkt toch niet dat ..., dat is toch niet eerlijk; "
             "positive reminder: dat weet je toch"),
    "wel.reassure_suppose": dict(
        label="Unstressed epistemic / reassuring wel",
        description="Unstressed: probably / may well / don't worry / settled certainty. Covers reassurance ('dat komt wel goed', 'ik doe het wel'), "
                    "supposition ('het zal wel', 'misschien vinden we wel iets', 'het kan wel even duren') and ironic settled certainty "
                    "('een schadevergoeding kunt u wel vergeten').",
        cues="het zal wel, dat komt wel goed, ik doe het wel, misschien ... wel, het kan wel even duren, kunt u wel vergeten",
        why_unsure=""),
    "wel.moderate_concession": dict(
        description="Unstressed 'wel' that moderates or hedges a claim or grants partial agreement: pretty / quite / fairly / to some extent "
                    "('wel leuk', 'best wel', 'ergens wel', 'toch wel genoeg'). Contrast with wel.contrast, which is stressed ('wél') and "
                    "contradicts a negative.",
        cues="wel leuk, best wel, ergens wel, toch wel genoeg, 'dat kan wel' (concession). Note: 'het kan wel even duren' is epistemic = reassure_suppose",
        why_unsure="Stress is invisible in writing, so some sentences stay ambiguous."),
    "wel.set_phrase": dict(cues="dank u wel, wel eens, wel degelijk"),
    "wel.other": dict(
        description="Everything else: Flemish/literary sentence-initial 'Wel, ...' (Well, ...), scalar 'wel + number' ('wel tien keer'), fragments. "
                    "Real modal-particle uses (for example 'kunt u wel vergeten') belong in reassure_suppose, not here."),
    "nou.pressing_question": dict(
        description="In direct or embedded questions: makes the question engaged, pressing, exasperated or rhetorical (so ... really / on earth). "
                    "Covers genuine pressing questions ('Wat vind jij er nou van?'), yes/no rhetorical questions ('Denk je nou echt ...') and "
                    "embedded wh-questions ('Ik snap niet wat je nou ...').",
        why_unsure=""),
    "nou.emphasis": dict(
        description="Declarative focus or pointing 'nou': 'dat is nou net/juist/precies/typisch/jammer', and wish-intensifying 'nou maar' "
                    "('was je nou maar eerder gekomen'). Embedded wh-questions ('ik snap niet wat je nou ...') are nou.pressing_question.",
        why_unsure=""),
    "nou.now_temporal": dict(
        cues="sentence-initial Nou with verb-second inversion ('Nou zijn we ...', 'Nou ga ik ...'); tot nou toe; vanaf nou; ik ga nou weg. "
             "Without inversion ('Nou, ik ga ...') it is nou.well_opener",
        why_unsure=""),
    "hoor.assert_reassure": dict(
        description="Default for warm assertions, offers, reassurances (including negative ones: 'niet nodig hoor', 'geeft niet hoor'), "
                    "announcements and admiration ('Nou, jij durft hoor!'). Final 'hoor' has one core meaning: take note, I mean it personally.",
        why_unsure="The three-way split classifies the host speech act; protest_correct is sparse and could be merged into this one."),
    "hoor.warn_remind": dict(
        description="Action-oriented: warnings, prohibitions, conditional consequences ('als ... dan ... hoor'), insistent reminders "
                    "('vertel het niemand hoor') and alerts that prompt action ('het stoplicht sprong op groen hoor'). "
                    "Playful or general statements of fact are assert_reassure.",
        why_unsure=""),
    "hoor.protest_correct": dict(
        description="Defends oneself or corrects a mistaken assumption or accusation: 'Het is niet mijn schuld, hoor', 'Het regent niet hoor'. "
                    "Negative reassurances ('het is niet nodig hoor') belong in assert_reassure.",
        cues="self-defence or correction of an assumption or accusation + hoor",
        why_unsure="Very sparse in the gold set (2 rows); could be merged into assert_reassure."),
    "hoor.verb": dict(cues="ik hoor, hoor eens, ik hoor bij, ik hoor te"),
    "gewoon.just_simply": dict(
        description="Minimizing, uncomplicated 'gewoon': downplays or removes the fuss. Covers imperatives and suggestions ('doe gewoon', "
                    "'laten we maar gewoon'), restrictive statements ('ik wil gewoon', 'gewoon vrienden', 'gewoon een woordspeling') and "
                    "matter-of-fact states ('hij staat er gewoon'). Substitution test: just / only / simply (no fuss)."),
    "gewoon.plainly_really": dict(
        description="Intensifying, blunt-reality 'gewoon': the speaker insists. Covers strong judgments ('gewoon de max', 'gewoon niet goed genoeg', "
                    "'gewoon een klucht', 'gewoon lawaai') and blunt persistence against expectation ('de repressie gaat gewoon door'). "
                    "Substitution test: plainly / downright / flat-out (where 'only/merely' fails).",
        why_unsure=""),
    "eigenlijk.hedge": dict(
        description="Softens or tones down a refusal, lack or obligation: 'not really' in 'ik hoef eigenlijk niet', 'we weten eigenlijk niks'; "
                    "'strictly speaking / ideally ... but' in 'eigenlijk zou ik ... moeten, maar'. Boundary with reveal: reveal corrects a false "
                    "assumption or discloses a candid truth ('heeft dat eigenlijk niet alleen gedaan', 'eigenlijk heb ik je nooit gemogen').",
        why_unsure=""),
    "hè.tag_agree": dict(
        description="At the end of a statement, invites agreement or confirmation, like 'isn't it?', 'don't you?'. Sentence-final 'hè' also "
                    "attaches to friendly reminders and imperatives ('Doe voorzichtig, hè!')."),
    "hè.huh_what": dict(
        description="Standalone interjection with high rising pitch: confusion, surprise, or asking to repeat ('Hè? / Hè?!'). "
                    "Punctuation and position separate it from relief_annoyance.",
        why_unsure=""),
    "hè.relief_annoyance": dict(
        description="Falling, sighing sentence-initial interjection, not a question: relief or annoyance ('Hè, lekker!', 'Hè hè!', 'Hè bah!', "
                    "'Hè, wat vervelend!').",
        why_unsure="No gold coverage yet; harvest dialogue examples before relying on it."),
}

# gold: sentence id -> changes (function / note / why / confidence), plus review status
GOLD_CHANGE = {
    "tatoeba:11018406:even": dict(function="even.short_time", note="Third-person narration of a brief drop-in: 'for a moment' (passes the 'heel even' test)."),
    "cv:1664:eens": dict(function="eens.impatient", note="Pointed urging in parliamentary register: try focusing on other groups for once."),
    "tatoeba:3616592:wel": dict(function="wel.reassure_suppose", note="Unstressed epistemic: it may well take a while."),
    "cv:20065:wel": dict(function="wel.reassure_suppose", note="Ironic settled certainty: you can safely forget about compensation."),
    "tatoeba:5404210:nou": dict(function="nou.pressing_question", note="Embedded wh-question with exasperated 'nou': what is it you find so interesting?"),
    "tatoeba:12993229:hoor": dict(function="hoor.assert_reassure", note="Playful emphatic assertion: girl's gotta sleep, you know."),
}
GOLD_KEEP_FIX = {
    "tatoeba:3039323:even": dict(note="'eens' is a separate softener; 'heel even' is the degree-modified temporal adverb.", why_unsure=""),
    "tatoeba:8266012:toch": dict(translation="They don't have a son, do they?"),
}
GOLD_QUALITY = {
    "tatoeba:11228100:eigenlijk": "slightly anglicized word order (natural: 'En eigenlijk heeft dit project iedereen nodig')",
    "tatoeba:12993229:hoor": "article-less 'Meisje moet slapen' is a calque of English",
    "tatoeba:8266012:toch": "Tatoeba English translation had the wrong polarity; corrected here",
}
GOLD_DROP = {"tatoeba:11263893:eens", "tatoeba:12378308:maar"}  # ungrammatical Dutch

# replacements and extra rows (labeled by Claude after the review; not yet reviewed)
GOLD_NEW = [
    ("tatoeba:1111404:eens", "eens.impatient", "high", "", "'Schiet toch eens op' = come on, hurry up."),
    ("tatoeba:9630080:eens", "eens.impatient", "high", "", "'Hou eens op' = pointed 'stop it already'."),
    ("tatoeba:12333185:maar", "maar.resigned", "high", "", "'Laten we maar hopen' = let's just hope (settling for hope)."),
    ("tatoeba:12333232:maar", "maar.resigned", "high", "", "'dan maar' = well then, goodbye (settling for it)."),
    ("tatoeba:394910:maar", "maar.go_ahead", "medium", "A reassuring offer rather than permission.", "'Laat dat maar aan mij over' = go ahead, leave it to me."),
]


def main():
    # ---- inventory
    inv = yaml.safe_load((D / "inventory.yaml").read_text(encoding="utf-8"))
    corrections = {r["function_id"]: r["reviewer_correction"].strip()
                   for r in csv.DictReader((D / "inventory_reviewed.csv").open(encoding="utf-8-sig"))}
    ids = {fn["id"] for p in inv.values() for fn in p["functions"]}
    assert set(INV_PATCH) <= ids, set(INV_PATCH) - ids
    touched = 0
    for p in inv.values():
        for fn in p["functions"]:
            fn.update(INV_PATCH.get(fn["id"], {}))
            fn["reviewed"] = True
            if corrections.get(fn["id"]):
                fn["review_note"] = corrections[fn["id"]]
                touched += 1
    (D / "inventory.yaml").write_text(yaml.safe_dump(inv, allow_unicode=True, sort_keys=False, width=120), encoding="utf-8")
    patched_without_note = [k for k in INV_PATCH if not corrections.get(k)]
    print(f"inventory: {touched} review notes recorded, {len(INV_PATCH)} functions patched; patched without a note: {patched_without_note}")
    unpatched = [k for k, v in corrections.items() if v and k not in INV_PATCH]
    print("review notes with no patch (no change needed):", unpatched)

    # ---- gold
    pool = {}
    for line in (ROOT / "data/private/particle_pool.jsonl").read_text(encoding="utf-8").splitlines():
        r = json.loads(line)
        pool[r["id"]] = r
    inv_ids = ids
    rows = list(csv.DictReader((D / "gold_reviewed.csv").open(encoding="utf-8-sig")))
    out = []
    for r in rows:
        if r["id"] in GOLD_DROP:
            continue
        status = "confirmed"
        if r["id"] in GOLD_CHANGE:
            r.update(GOLD_CHANGE[r["id"]], confidence="high", why_unsure="")
            status = "changed"
        if r["id"] in GOLD_KEEP_FIX:
            r.update(GOLD_KEEP_FIX[r["id"]])
        r["quality_note"] = GOLD_QUALITY.get(r["id"], "")
        r["review"] = status
        assert r["function"] in inv_ids, r["function"]
        out.append(r)
    for rid, fn, conf, why, note in GOLD_NEW:
        base = pool[rid]
        out.append({"id": rid, "particle": base["particle"], "sentence": base["text"], "translation": base["translation"] or "",
                    "function": fn, "note": note, "confidence": conf, "why_unsure": why, "split": "train", "source": base["src"],
                    "reviewer_correction": "", "quality_note": "", "review": "new (replacement/extra, not yet reviewed)"})
        assert fn in inv_ids
    cols = ["id", "particle", "sentence", "translation", "function", "note", "confidence", "why_unsure", "split", "source",
            "review", "quality_note", "reviewer_correction"]
    with (D / "gold.csv").open("w", newline="", encoding="utf-8-sig") as f:
        w = csv.DictWriter(f, fieldnames=cols, extrasaction="ignore")
        w.writeheader()
        w.writerows(out)
    from collections import Counter
    print(f"gold: {len(out)} rows | review status {dict(Counter(r['review'] for r in out))} | split {dict(Counter(r['split'] for r in out))}")


if __name__ == "__main__":
    main()
