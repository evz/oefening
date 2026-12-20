#!/usr/bin/env python3
"""One-off: write content/particles/sets.yaml and sets_for_review.csv (first draft by Claude, to be reviewed).

A set is one sentence frame in 3-5 versions (none / different particles). Each question describes a nuance and asks which version
carries it; the choices are the answer plus up to three other versions, so a wrong answer is another particle, not just "no particle".
Replaces the earlier two-option pairs (pairs.yaml, kept for reference).
"""
import csv
from pathlib import Path

import yaml

D = Path(__file__).resolve().parent.parent.parent / "content" / "particles"
H, M = "high", "medium"


def v(id_, text, gloss, function=None):
    d = {"id": id_, "text": text, "gloss": gloss}
    if function:
        d["function"] = function
    return d


def q(text, answer, explanation):
    return {"q": text, "answer": answer, "explanation": explanation}


SETS = [
 ("deur", H, "", [
   v("none", "Doe de deur dicht.", "a plain command"),
   v("even", "Doe de deur even dicht.", "a light, casual request", "even.softener"),
   v("maar", "Doe de deur maar dicht.", "go ahead and close it", "maar.go_ahead"),
   v("nou", "Doe nou de deur dicht!", "come on, close it", "nou.impatient")],
  [q("Which version is a light, casual request?", "even", "'even' makes the request small: just close the door."),
   q("Which version gives the go-ahead: 'fine, close it'?", "maar", "'maar' lets or encourages the listener to do it."),
   q("Which version sounds impatient: 'come on, close the door'?", "nou", "'nou' in an imperative urges the listener.")]),
 ("weer", H, "", [
   v("none", "Het is mooi weer.", "a plain statement"),
   v("he", "Het is mooi weer, hè?", "invites the listener to agree", "hè.tag_agree"),
   v("hoor", "Het is mooi weer, hoor.", "a warm assertion: 'I'm telling you'", "hoor.assert_reassure"),
   v("eigenlijk", "Het is eigenlijk mooi weer.", "points out the real situation, against what was assumed", "eigenlijk.reveal")],
  [q("Which version invites the listener to agree?", "he", "Tag 'hè?' asks for agreement."),
   q("Which version is a warm, friendly assertion ('I'm telling you')?", "hoor", "Final 'hoor': take note, I mean it."),
   q("Which version points out the real situation, against what was assumed?", "eigenlijk", "'eigenlijk' = actually / in fact.")]),
 ("gaan", H, "", [
   v("none", "Ik wil niet gaan.", "a plain refusal"),
   v("eigenlijk", "Ik wil eigenlijk niet gaan.", "a softened refusal: not really", "eigenlijk.hedge"),
   v("gewoon", "Ik wil gewoon niet gaan.", "no particular reason: I just don't want to", "gewoon.just_simply"),
   v("hoor", "Ik wil niet gaan, hoor.", "friendly but firm: take note", "hoor.assert_reassure")],
  [q("Which version softens the refusal ('not really')?", "eigenlijk", "'eigenlijk' tones the refusal down."),
   q("Which version gives no further reason: 'I just don't want to'?", "gewoon", "'gewoon' removes any complication: simply so."),
   q("Which version is friendly but firm, 'mind you, I'm not going'?", "hoor", "Final 'hoor' says: take note, I mean it.")]),
 ("wat", H, "", [
   v("none", "Wat is dat?", "a plain question"),
   v("nou", "Wat is dat nou?", "exasperated: what on earth is that?", "nou.pressing_question"),
   v("eigenlijk", "Wat is dat eigenlijk?", "curious: what is that, anyway?", "eigenlijk.question_anyway")],
  [q("Which version sounds exasperated?", "nou", "'nou' makes the question pressing or exasperated."),
   q("Which version is curious: 'what is that, actually?'", "eigenlijk", "'eigenlijk' adds 'anyway / actually'.")]),
 ("later", M, "The maar and gewoon readings depend on context and intonation.", [
   v("none", "Ik doe het later.", "a plain statement"),
   v("wel", "Ik doe het later wel.", "I'll take care of it, don't worry", "wel.reassure_suppose"),
   v("maar", "Ik doe het later maar.", "well, then I'll just do it later (settling)", "maar.resigned"),
   v("gewoon", "Ik doe het later gewoon.", "I'll simply do it later, no fuss", "gewoon.just_simply")],
  [q("Which version reassures: 'I'll take care of it, don't worry'?", "wel", "Unstressed 'wel' adds calm confidence."),
   q("Which version settles for a second-best: 'well, then I'll do it later'?", "maar", "'maar' marks the speaker's acceptance."),
   q("Which version says 'I'll simply do it later, no fuss'?", "gewoon", "'gewoon' removes the fuss.")]),
 ("huis", M, "The contrast depends on intonation.", [
   v("none", "Ga naar huis.", "a plain command"),
   v("maar", "Ga maar naar huis.", "permission: you may go home", "maar.go_ahead"),
   v("toch", "Ga toch naar huis!", "urging, with a hint of impatience", "toch.urge")],
  [q("Which version gives permission, 'you may go home'?", "maar", "'maar' is hearer-directed permission."),
   q("Which version urges the listener, with a hint of impatience?", "toch", "'toch' in an imperative urges or reproaches.")]),
 ("eerlijk", M, "The eigenlijk version could also be read as a hedge.", [
   v("none", "Dat is niet eerlijk.", "a plain statement"),
   v("toch", "Dat is toch niet eerlijk!", "protest: surely that's not fair", "toch.surely_obvious"),
   v("gewoon", "Dat is gewoon niet eerlijk!", "blunt: flat-out not fair", "gewoon.plainly_really"),
   v("eigenlijk", "Dat is eigenlijk niet eerlijk.", "a candid, mild admission: actually it isn't fair", "eigenlijk.reveal")],
  [q("Which version protests, as if the speaker can't accept it?", "toch", "'toch' appeals to what should be obvious."),
   q("Which version is blunt and insists flat-out?", "gewoon", "'gewoon' intensifies: plainly not fair."),
   q("Which version mildly admits what the speaker really thinks?", "eigenlijk", "'eigenlijk' reveals the real view, gently.")]),
 ("komen", H, "", [
   v("none", "Hij komt vanavond.", "a plain statement"),
   v("toch", "Hij komt vanavond, toch?", "asks the listener to confirm", "toch.confirm_tag"),
   v("wel", "Hij komt vanavond wel.", "he'll come, don't worry", "wel.reassure_suppose")],
  [q("Which version asks the listener to confirm?", "toch", "A tag 'toch?' seeks confirmation."),
   q("Which version reassures that he will come?", "wel", "Unstressed 'wel': he'll come, no need to worry.")]),
 ("proberen", M, "These three are close in meaning; context decides.", [
   v("none", "Probeer het.", "a plain command"),
   v("eens", "Probeer het eens.", "why not try it once: a friendly invitation", "eens.invite_soften"),
   v("maar", "Probeer het maar.", "go ahead and try, if you dare", "maar.go_ahead"),
   v("gewoon", "Probeer het gewoon.", "just try, it's simple", "gewoon.just_simply")],
  [q("Which version is a friendly invitation: 'why not try it once'?", "eens", "'eens' makes it a small one-off to try."),
   q("Which version gives the go-ahead, even as a challenge: 'go ahead and try'?", "maar", "'maar' is permission or challenge."),
   q("Which version says 'just try it, it's easy'?", "gewoon", "'gewoon' downplays the effort.")]),
 ("wachten", M, "'Wacht maar' as a threat is idiomatic.", [
   v("none", "Wacht.", "a plain command"),
   v("even", "Wacht even.", "wait a moment (light request)", "even.softener"),
   v("maar", "Wacht maar!", "a warning: just you wait", "maar.go_ahead")],
  [q("Which version is a light request to wait a moment?", "even", "'even' keeps the request small."),
   q("Which version is a warning or challenge: 'just you wait'?", "maar", "'Wacht maar!' uses 'maar' as a challenge.")]),
 ("lekker", M, "Several close nuances; wel and gewoon depend on stress.", [
   v("none", "Dat is lekker.", "a plain statement"),
   v("wel", "Dat is wel lekker.", "quite nice: a moderate affirmation", "wel.moderate_concession"),
   v("gewoon", "Dat is gewoon lekker!", "emphatic: simply delicious", "gewoon.plainly_really"),
   v("hoor", "Dat is lekker, hoor.", "a warm assertion: I'm telling you", "hoor.assert_reassure"),
   v("he", "Dat is lekker, hè?", "invites the listener to agree", "hè.tag_agree")],
  [q("Which version invites the listener to agree?", "he", "Tag 'hè?' asks for agreement."),
   q("Which version is a warm assertion: 'I'm telling you, it's good'?", "hoor", "Final 'hoor': take note."),
   q("Which version is emphatic: 'it is simply delicious'?", "gewoon", "'gewoon' intensifies the judgment."),
   q("Which version is moderate: 'it is quite nice'?", "wel", "Unstressed 'wel' moderates the claim.")]),
 ("praten", M, "even and eens are close here.", [
   v("none", "Laten we praten.", "a plain suggestion"),
   v("even", "Laten we even praten.", "let's have a quick chat", "even.softener"),
   v("eens", "Laten we eens praten.", "let's talk (for a change / about this)", "eens.invite_soften"),
   v("maar", "Laten we maar praten.", "well, then let's talk (settling for it)", "maar.resigned")],
  [q("Which version settles for talking: 'well, then let's talk'?", "maar", "'maar' marks the speaker's acceptance."),
   q("Which version suggests only a quick chat?", "even", "'even' keeps it small and brief.")]),
]


def main():
    out, rows = [], []
    for sid, conf, why, variants, questions in SETS:
        ids = {x["id"] for x in variants}
        for qq in questions:
            assert qq["answer"] in ids, (sid, qq["answer"])
            assert any(x["id"] == qq["answer"] and x.get("function") for x in variants), (sid, "answer needs a function")
        out.append({"id": sid, "confidence": conf, "why_unsure": why, "variants": variants, "questions": questions})
        for i, qq in enumerate(questions):
            ans = next(x for x in variants if x["id"] == qq["answer"])
            rows.append({"id": f"{sid}:{i}", "question": qq["q"], "correct_version": ans["text"], "correct_function": ans["function"],
                         "all_versions": " || ".join(f"{x['text']} [{x['gloss']}]" for x in variants), "explanation": qq["explanation"],
                         "confidence": conf, "why_unsure": why, "reviewer_correction": ""})
    (D / "sets.yaml").write_text(yaml.safe_dump(out, allow_unicode=True, sort_keys=False, width=140), encoding="utf-8")
    with (D / "sets_for_review.csv").open("w", newline="", encoding="utf-8-sig") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)
    print(len(out), "sets,", len(rows), "questions ->", D / "sets.yaml")


if __name__ == "__main__":
    main()
