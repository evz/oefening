#!/usr/bin/env python3
"""One-off: write content/particles/pairs.yaml and pairs_for_review.csv (first draft by Claude, to be reviewed).

A pair shows two versions of a sentence; each question asks which version carries a stated nuance.
Plain pairs contrast a particle with its absence; cross pairs contrast two particles, so picking "the one with the particle"
is not enough.
"""
import csv
from pathlib import Path

import yaml

D = Path(__file__).resolve().parent.parent.parent / "content" / "particles"
H, M = "high", "medium"


def q(text, answer, function, explanation):
    return {"q": text, "answer": answer, "function": function, "explanation": explanation}


PAIRS = [
 # --- plain pairs: particle vs no particle
 ("even-1", "Kun je de deur dichtdoen?", "Kun je de deur even dichtdoen?", H, "",
  [q("Which version makes the request sound light, as if it costs almost no effort?", "b", "even.softener",
     "'even' presents the request as small and casual: could you just close the door.")]),
 ("even-2", "Ik wacht.", "Ik wacht even.", M, "'Ik wacht' alone can also mean 'I'm waiting (now)'.",
  [q("Which version says the waiting will only be brief?", "b", "even.short_time", "'even' here is the temporal adverb: for a short while.")]),
 ("eens-1", "Vertel me over je weekend.", "Vertel me eens over je weekend.", H, "",
  [q("Which version sounds like a friendly invitation rather than a bare command?", "b", "eens.invite_soften",
     "'eens' turns the command into a casual invitation: go on, tell me.")]),
 ("eens-2", "Schiet op!", "Schiet toch eens op!", H, "",
  [q("Which version shows impatience: 'come on, hurry up already'?", "b", "eens.impatient",
     "'toch eens' adds impatience: the listener should have done this long ago.")]),
 ("maar-1", "Ik heb twee euro.", "Ik heb maar twee euro.", H, "",
  [q("Which version stresses that two euros is very little?", "b", "maar.only_small", "'maar' + number = only: it makes the amount small.")]),
 ("maar-2", "Neem een koekje.", "Neem maar een koekje.", H, "",
  [q("Which version is an encouraging offer: 'go ahead, take one'?", "b", "maar.go_ahead", "'maar' with an imperative gives permission or encouragement.")]),
 ("toch-1", "Dat is niet eerlijk.", "Dat is toch niet eerlijk?", H, "",
  [q("Which version protests, as if the speaker can't accept it?", "b", "toch.surely_obvious",
     "'toch' appeals to what should be obvious: surely that's not fair.")]),
 ("toch-2", "Hij komt vanavond.", "Hij komt vanavond, toch?", H, "",
  [q("Which version asks the listener to confirm?", "b", "toch.confirm_tag", "A tag 'toch?' seeks confirmation of what the speaker assumes.")]),
 ("wel-1", "Ik heb het gedaan.", "Ik heb het wél gedaan.", M, "Stress is shown by the accent; in plain text 'wel' is ambiguous.",
  [q("Which version pushes back against a doubt: 'I DID do it'?", "b", "wel.contrast", "Stressed 'wél' affirms against an expectation of the opposite.")]),
 ("wel-2", "Dat komt goed.", "Dat komt wel goed.", H, "",
  [q("Which version sounds more reassuring, 'it'll be fine'?", "b", "wel.reassure_suppose", "Unstressed 'wel' adds calm confidence: don't worry.")]),
 ("nou-1", "Wat is dat?", "Wat is dat nou?", H, "",
  [q("Which version sounds exasperated?", "b", "nou.pressing_question", "'nou' makes the question pressing or exasperated: what on earth is that?")]),
 ("nou-2", "Doe niet zo vervelend!", "Doe nou niet zo vervelend!", H, "",
  [q("Which version sounds like 'come on, stop it'?", "b", "nou.impatient", "'nou' in an imperative urges or pleads.")]),
 ("hoor-1", "Ik kom morgen.", "Ik kom morgen, hoor.", H, "",
  [q("Which version reassures or insists in a friendly way: 'I'll be there, you know'?", "b", "hoor.assert_reassure",
     "Final 'hoor' says: take note, I mean it.")]),
 ("hoor-2", "Het is niet erg.", "Het is niet erg, hoor.", H, "",
  [q("Which version reassures the listener?", "b", "hoor.assert_reassure", "'hoor' turns a plain statement into a warm reassurance.")]),
 ("gewoon-1", "Vraag het hem.", "Vraag het hem gewoon.", H, "",
  [q("Which version says 'just ask him, it's simple'?", "b", "gewoon.just_simply", "'gewoon' removes the fuss: just do it.")]),
 ("gewoon-2", "Dat is niet goed genoeg!", "Dat is gewoon niet goed genoeg!", H, "",
  [q("Which version is blunter, insisting flat-out?", "b", "gewoon.plainly_really", "'gewoon' intensifies: plainly, simply not good enough.")]),
 ("eigenlijk-1", "Ik wil niet gaan.", "Ik wil eigenlijk niet gaan.", H, "",
  [q("Which version softens the refusal ('not really')?", "b", "eigenlijk.hedge", "'eigenlijk' tones the refusal down.")]),
 ("eigenlijk-2", "Hoe oud ben je?", "Hoe oud ben je eigenlijk?", H, "",
  [q("Which version adds 'anyway' curiosity, as if it should have been asked earlier?", "b", "eigenlijk.question_anyway",
     "'eigenlijk' in a question: how old are you, anyway?")]),
 ("he-1", "Het is mooi weer.", "Het is mooi weer, hè?", H, "",
  [q("Which version invites the listener to agree?", "b", "hè.tag_agree", "Tag 'hè?' asks for agreement: isn't it nice weather.")]),
 ("he-2", "Doe voorzichtig!", "Doe voorzichtig, hè!", M, "Friendly-reminder use is less common in my data.",
  [q("Which version adds a friendly reminder?", "b", "hè.tag_agree", "'hè' on an imperative makes it a friendly reminder: mind you're careful.")]),
 # --- cross pairs: two particles
 ("cross-maar-toch", "Ga maar naar huis.", "Ga toch naar huis.", M, "'Ga toch naar huis' is natural, but the contrast depends on intonation.",
  [q("Which one gives permission or encouragement ('go ahead')?", "a", "maar.go_ahead", "'maar' is hearer-directed permission."),
   q("Which one urges the listener, with a hint of impatience?", "b", "toch.urge", "'toch' in an imperative urges or reproaches.")]),
 ("cross-toch-wel", "Hij komt toch?", "Hij komt wel.", H, "",
  [q("Which one asks for confirmation?", "a", "toch.confirm_tag", "'toch' inside a question seeks confirmation."),
   q("Which one reassures that he will come?", "b", "wel.reassure_suppose", "Unstressed 'wel' adds confidence: he'll come, don't worry.")]),
 ("cross-eigenlijk-gewoon", "Ik wil eigenlijk niet.", "Ik wil gewoon niet.", M, "'gewoon niet' could also be read as emphatic.",
  [q("Which one softens the refusal ('not really')?", "a", "eigenlijk.hedge", "'eigenlijk' tones it down."),
   q("Which one gives no further reason: 'I just don't want to'?", "b", "gewoon.just_simply", "'gewoon' removes any complication: just so.")]),
 ("cross-nou-eigenlijk", "Wat is dat nou?", "Wat is dat eigenlijk?", H, "",
  [q("Which one sounds exasperated?", "a", "nou.pressing_question", "'nou' makes the question pressing."),
   q("Which one is curious: 'what is that, actually?'", "b", "eigenlijk.question_anyway", "'eigenlijk' adds 'anyway / actually'.")]),
 ("cross-even-nou", "Kom even hier.", "Kom nou hier.", M, "'Kom nou hier' is a bit unusual without a following clause.",
  [q("Which one is a light, casual request?", "a", "even.softener", "'even' makes the request small."),
   q("Which one sounds impatient: 'come on, over here'?", "b", "nou.impatient", "'nou' in an imperative urges.")]),
 ("cross-hoor-he", "Dat is lekker, hoor.", "Dat is lekker, hè?", H, "",
  [q("Which one asserts something warmly ('I'm telling you')?", "a", "hoor.assert_reassure", "Final 'hoor' = take note, I mean it."),
   q("Which one asks the listener to agree?", "b", "hè.tag_agree", "Tag 'hè?' seeks agreement.")]),
 ("cross-eens-maar", "Probeer het eens.", "Probeer het maar.", M, "Very close in meaning; context decides.",
  [q("Which one invites the listener to try something small: 'why not try it once'?", "a", "eens.invite_soften", "'eens' = a casual one-off invitation."),
   q("Which one gives permission: 'go ahead and try'?", "b", "maar.go_ahead", "'maar' = permission or encouragement.")]),
]


def main():
    items = [{"id": pid, "a": a, "b": b, "confidence": conf, "why_unsure": why, "questions": qs} for pid, a, b, conf, why, qs in PAIRS]
    (D / "pairs.yaml").write_text(yaml.safe_dump(items, allow_unicode=True, sort_keys=False, width=140), encoding="utf-8")
    rows = []
    for it in items:
        for i, qq in enumerate(it["questions"]):
            rows.append({"id": f"{it['id']}:{i}", "version_a": it["a"], "version_b": it["b"], "question": qq["q"], "correct_answer": qq["answer"],
                         "function": qq["function"], "explanation": qq["explanation"], "confidence": it["confidence"],
                         "why_unsure": it["why_unsure"], "reviewer_correction": ""})
    with (D / "pairs_for_review.csv").open("w", newline="", encoding="utf-8-sig") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)
    print(len(items), "pairs,", len(rows), "questions ->", D / "pairs.yaml")


if __name__ == "__main__":
    main()
