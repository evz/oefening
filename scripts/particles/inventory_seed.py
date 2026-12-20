#!/usr/bin/env python3
"""One-off: write content/particles/inventory.yaml (first draft by Claude, to be reviewed).

After review the YAML is the source of truth; edit that, not this script.

kind: particle      a modal / discourse particle use (what the exercise teaches)
      adverb        an ordinary adverb use of the same word (still useful as a contrast)
      not_particle  a different word or sense altogether
confidence: how sure the drafter is that the function exists as described and is cut sensibly.
"""
from pathlib import Path

import yaml

OUT = Path(__file__).resolve().parent.parent.parent / "content" / "particles" / "inventory.yaml"


def f(id_, kind, label, description, cues, english, confidence="high", why_unsure=""):
    return {"id": id_, "kind": kind, "label": label, "description": description, "cues": cues, "english": english,
            "confidence": confidence, "why_unsure": why_unsure}


def other(p):
    return f(f"{p}.other", "not_particle", "Other / unclear",
             "Fixed expression, fragment, or a use that fits none of the functions above.", "", "", "high")


INVENTORY = {
    "even": {
        "summary": "Makes a request, instruction or announcement sound small and casual, as if it costs hardly any time or effort.",
        "functions": [
            f("even.softener", "particle", "Softener (\"just\")",
              "Makes a request, command or announcement sound light and unimposing: it will only take a moment and is no big deal. "
              "Also softens a refusal (\"nu even niet\"). Often the speaker is not literally measuring time.",
              "with imperatives and polite questions (kun je ... even, mag ik ... even, wacht even); in announcements (ik ga even ...)",
              "just / quickly / for a sec", "high",
              "The boundary with short_time is blurry; many sentences are both. I label by what the sentence is doing: asking or announcing = softener."),
            f("even.short_time", "adverb", "Short duration",
              "Literally for a short while; the length of time is the point, not politeness.",
              "nog even (a bit longer), heel even, even later, even geduld",
              "for a moment / a little while", "medium",
              "Overlaps with the softener use. Needs a native check on where to draw the line."),
            f("even.equal", "not_particle", "Equal degree",
              "even + adjective/adverb (+ als) means 'equally': the same degree, not a particle at all.",
              "even groot (als), even oud, even vaak", "equally / just as", "high"),
            other("even"),
        ],
    },
    "eens": {
        "summary": "In requests it invites the listener to do something as a small, casual one-off; elsewhere it is an ordinary adverb (once, ever, even).",
        "functions": [
            f("eens.invite_soften", "particle", "Casual invitation / softener",
              "In imperatives and suggestions it presents the action as a small, friendly, one-off thing: go on, have a look.",
              "imperative or request: kijk eens, vertel eens, probeer het eens, laten we eens kijken, zou je eens ...",
              "just / why not / go on", "high"),
            f("eens.impatient", "particle", "Impatience / reproach",
              "Together with toch or nou, urges the listener to finally do what they should have done long ago; or reproaches.",
              "toch eens, nou eens, eindelijk eens + imperative or complaint", "come on, finally / for once", "medium",
              "Hard to tell from the invitation use; the cue is mostly the company of toch/nou/eindelijk."),
            f("eens.ever_sometime", "adverb", "Once / ever / sometime",
              "At some time (past or future), or ever: ooit al eens, wel eens (sometimes), er was eens (once upon a time).",
              "past or future time, often with ooit, wel, al; 'er was eens'", "once / ever / sometime", "medium",
              "Merges 'once in the past', 'ever' and 'sometimes' into one function; a teacher may want to split them."),
            f("eens.again", "adverb", "Once more (nog eens)",
              "nog eens = once more, again.", "nog eens, nog een keer", "once more / again", "high"),
            f("eens.not_even", "adverb", "Not even (niet eens)",
              "niet eens = not even; marks an extreme case.", "niet eens, zelfs niet eens", "not even", "high"),
            f("eens.agree", "not_particle", "Agree (het eens zijn)",
              "het eens zijn (met) = to agree. A different word 'eens' (adjective) in a fixed expression.",
              "ik ben het (er) mee eens", "agree", "high"),
            other("eens"),
        ],
    },
    "maar": {
        "summary": "Beyond 'but': tells the listener to go ahead, signals resignation or 'might as well', means 'only', or 'on and on'.",
        "functions": [
            f("maar.go_ahead", "particle", "Go ahead / encouragement",
              "With imperatives and offers: permission, encouragement, 'feel free', or a casual order. The speaker lets or urges the listener to just do it.",
              "imperative + maar: ga maar, zeg het maar, neem maar, geef het maar toe, doe me maar ...", "go ahead / just / feel free", "high",
              "'Doe me maar een biertje' (a casual order) might deserve its own function."),
            f("maar.resigned", "particle", "Resignation / 'might as well'",
              "The speaker does not mind or accepts a second-best: 'then let's just ...', 'let them talk', 'never mind'.",
              "dan ... maar, laat maar, we gaan maar, laat ze maar", "might as well / never mind / let them", "medium",
              "Close to go_ahead; the difference is whose attitude is expressed (hearer's freedom vs speaker's acceptance)."),
            f("maar.only_small", "adverb", "Only / just (downplaying)",
              "maar + number or small thing = only, just; makes it small.",
              "maar één, maar een beetje, alleen maar, het is maar ...", "only / just", "high"),
            f("maar.keep_on", "adverb", "Keep on (without stopping)",
              "Repeated or unending action: on and on, always.",
              "altijd maar, bleef maar + verb, het gaat maar door", "on and on / keep ...ing", "high"),
            f("maar.if_only", "particle", "Wish (if only)",
              "In a wish: if only. Usually with a past-tense wish.",
              "(was/had) ... maar, with nou/toch", "if only", "high"),
            f("maar.but", "not_particle", "But (conjunction)",
              "The conjunction 'but': not a particle.", "after a comma or starting a clause", "but", "high"),
            other("maar"),
        ],
    },
    "toch": {
        "summary": "Appeals to what should already be clear or shared, expresses urging or exasperation, or means 'nevertheless'.",
        "functions": [
            f("toch.urge", "particle", "Urging / impatience / reproach",
              "In imperatives and exclamations: urges, pleads or reproaches. The speaker finds it obvious the listener should act or stop.",
              "imperative + toch (soms toch eens, toch niet): wees toch niet zo ..., kom toch, laat ons toch niet ...",
              "come on / do ... already / don't be so ...", "high"),
            f("toch.confirm_tag", "particle", "Seeking confirmation",
              "Expects a yes: the speaker thinks something is true and asks for confirmation, at the end ('..., toch?') or inside a question.",
              "'..., toch?' at the end; toch inside a yes/no question with the facts assumed", "right? / isn't it? / ... don't you?", "high"),
            f("toch.surely_obvious", "particle", "Surely / appeal to the obvious",
              "In rhetorical questions and objections: the speaker appeals to what should be obvious or shared and cannot believe otherwise.",
              "negative rhetorical question or protest: dat kan toch niet, u denkt toch niet dat ..., dat is toch niet eerlijk",
              "surely ... not / you can't possibly ...", "high",
              "Overlaps with confirm_tag when the question is negative; I called it surely_obvious when the speaker is objecting."),
            f("toch.wh_exclaim", "particle", "Puzzlement / admiration in wh- and exclamations",
              "In how/why-questions and 'wat ... toch' exclamations: expresses wonder, frustration or admiration; 'how on earth', 'what a ...'.",
              "hoe/waarom/wat ... toch; wat een ... toch", "how on earth / what a ...", "high"),
            f("toch.nevertheless", "adverb", "Nevertheless / after all",
              "Contrast with what was expected: all the same, even so, yet.",
              "en toch, maar toch, toch nog, Toch + verb at the start", "yet / still / nevertheless / after all", "high"),
            other("toch"),
        ],
    },
    "wel": {
        "summary": "Stresses that something does hold (against expectation), or reassures, softens a wish, concedes a little, or appears in fixed phrases.",
        "functions": [
            f("wel.contrast", "particle", "It does hold (contrast with a negative)",
              "Stressed 'wel' affirms the positive side against a negative expectation or contrast: 'I did ...', 'but it is ...'.",
              "stress on wel; contrast: niet X maar wel Y; ik heb het wel gedaan", "do/does/did (stressed) / but it is", "high",
              "Stress is not visible in writing, so some sentences are ambiguous."),
            f("wel.reassure_suppose", "particle", "Reassuring supposition (\"it'll be fine\")",
              "Unstressed: calm confidence or supposition; no need to worry, it will probably work out; or 'I'll take care of it'.",
              "het zal wel, dat komt wel goed, ik doe het wel, misschien ... wel", "it'll be fine / I'll manage / probably", "medium",
              "'Misschien vinden we wel iets' (might well find) may be a different nuance."),
            f("wel.would_like", "particle", "'Wouldn't mind' (zou wel ...)",
              "With zou/kan: a mild, indirect wish or willingness: I wouldn't mind / I'd quite like.",
              "ik zou wel ..., dat lust ik wel", "I wouldn't mind / I'd like", "high"),
            f("wel.moderate_concession", "particle", "Moderate affirmation / concession",
              "Grants something reluctantly or partly: 'quite', 'to some extent', 'I do admit'.",
              "ergens wel, wel leuk, kan wel, best wel", "quite / to some extent / I do admit", "medium",
              "Blurry boundary with contrast; may need merging."),
            f("wel.of_wel_tag", "particle", "Tag after a negative (…, of wel?)",
              "Tag question after a negative statement, expecting the speaker's doubt to be confirmed: '..., of wel?'.",
              "..., of wel? at the end", "..., do you / does she?", "high"),
            f("wel.set_phrase", "not_particle", "Fixed phrases (dank je wel, wel eens)",
              "Part of a fixed expression: dank je wel (thank you), wel eens (sometimes/ever), wel degelijk (certainly).",
              "dank u wel, wel eens, wel degelijk, welke", "thanks / ever / sometimes", "high"),
            other("wel"),
        ],
    },
    "nou": {
        "summary": "Colloquial 'well' and 'now': opens a reply, marks resignation, or turns a question or command into something pressing or exasperated.",
        "functions": [
            f("nou.well_opener", "particle", "Well, … (discourse opener)",
              "Sentence-initial: signals a reply, hesitation, transition, or emphatic agreement.",
              "Nou, ... at the start", "well / so", "high"),
            f("nou.nou_ja", "particle", "Nou ja (oh well)",
              "Fixed expression of resignation or shrugging acceptance.", "nou ja", "oh well / well then", "high"),
            f("nou.pressing_question", "particle", "Pressing / rhetorical question",
              "In questions it makes the question pressing, exasperated or rhetorical: the expected answer is 'nobody', 'nothing' or 'nonsense'.",
              "wh-questions and yes/no questions with nou: wie ... nou, wat ... nou, hoe kom je daar nou bij, denk je nou echt ...",
              "on earth / really / then", "high",
              "A genuine 'so what do you think?' question ('wat vind jij er nou van') is borderline."),
            f("nou.impatient", "particle", "Impatience / 'come on'",
              "In imperatives and demands: urges or pleads, implying the listener should stop or decide.",
              "doe nou niet zo, kom nou, wil je nou ... of niet", "come on / now stop / make up your mind", "high"),
            f("nou.emphasis", "particle", "Emphasis (nou net, nou maar)",
              "Adds emphasis: precisely, exactly, or intensifies a wish.", "nou net, nou juist, was ... nou maar", "precisely / just", "medium",
              "Thin category; check whether it should be merged."),
            f("nou.now_temporal", "adverb", "Now (colloquial nu)",
              "Colloquial 'nu': at this moment, as things stand.", "nou zijn we ..., ben je nou al ...", "now", "medium"),
            other("nou"),
        ],
    },
    "hoor": {
        "summary": "Sentence-final 'hoor' adds friendliness or insistence: reassures, warns or gently contradicts. Otherwise it is just the verb horen.",
        "functions": [
            f("hoor.assert_reassure", "particle", "Friendly assertion / reassurance",
              "At the end of a statement: reassures, softens, or emphasises in a friendly way ('I'm telling you', 'don't worry').",
              "sentence-final hoor, often after a comma; offers, reassurance, mild emphatic statements",
              "you know / I assure you / don't worry", "medium",
              "The three particle functions of hoor overlap a lot; I split them by purpose (reassure, warn, protest)."),
            f("hoor.warn_remind", "particle", "Warning / insistent reminder",
              "Attached to an instruction or a conditional warning to stress it: don't forget, or else.",
              "als je ..., dan ... hoor; vertel het niemand hoor", "mind you / remember", "medium"),
            f("hoor.protest_correct", "particle", "Gentle protest / correction",
              "Politely contradicts an assumption or asserts a fact against expectation: 'it's not my fault'.",
              "negative statement + hoor", "you know / for your information", "medium"),
            f("hoor.verb", "not_particle", "The verb horen (hear / ought / belong)",
              "Not a particle: 'hoor' is a form of the verb horen.", "ik hoor, hoor eens, hoort bij", "hear / ought to", "high"),
            other("hoor"),
        ],
    },
    "gewoon": {
        "summary": "'Just', 'simply': plays something down as simple, or insists that something is plainly so.",
        "functions": [
            f("gewoon.just_simply", "particle", "Just / simply (no fuss)",
              "Presents the action as simple, direct or without complication; in imperatives 'just do it', in statements 'I only want ...'.",
              "doe gewoon, ik wil gewoon, ik wou je gewoon zeggen, gewoon vrienden", "just / simply", "high"),
            f("gewoon.plainly_really", "particle", "Plainly / really (emphatic)",
              "Emphatic: the speaker insists something is plainly the case, often exasperated or admiring: 'that's simply not good enough'.",
              "is gewoon + noun/adjective; strong judgments", "simply / plain / really / just", "medium",
              "Overlaps with just_simply; the split is about 'downplay' versus 'insist'."),
            f("gewoon.ordinary", "not_particle", "Ordinary / usual (adjective)",
              "The adjective: ordinary, normal, usual; also 'gewoon zijn te' = to be used to.", "een gewoon mens, heel gewoon, gewoon om te", "ordinary / usual", "high"),
            other("gewoon"),
        ],
    },
    "eigenlijk": {
        "summary": "'Actually': reveals the real situation or a softer truth, or turns a question into an 'anyway' question.",
        "functions": [
            f("eigenlijk.reveal", "particle", "Actually (revealing the real situation)",
              "Points to what is really true, often against appearances or expectation, or gently corrects an assumption.",
              "in statements: dat is eigenlijk ..., eigenlijk heb ik ... nooit ...", "actually / in fact / as a matter of fact", "high"),
            f("eigenlijk.question_anyway", "particle", "Anyway (in questions)",
              "In questions: 'anyway / in fact'; asks the thing that should have been asked, often with mild challenge or a topic shift.",
              "wie/wat/hoe ... eigenlijk?", "anyway / actually / by the way", "high"),
            f("eigenlijk.hedge", "particle", "Hedge ('not really', 'ideally')",
              "Softens a statement or refusal: not really, if I'm honest; 'eigenlijk zou ik ..., maar'.",
              "ik hoef eigenlijk niet, eigenlijk zou ik ... moeten", "not really / to be honest / ideally", "medium",
              "Difficult to separate from reveal in negative sentences."),
            other("eigenlijk"),
        ],
    },
    "hè": {
        "summary": "Tag-question 'hè?': invites the listener to agree. Also an interjection (huh? / phew).",
        "functions": [
            f("hè.tag_agree", "particle", "Tag: seeking agreement",
              "At the end of a statement, invites agreement or confirmation, like 'isn't it?', 'don't you?'.",
              ", hè? at the end of a statement", "isn't it? / right? / don't you?", "high"),
            f("hè.huh_what", "particle", "Huh? / what? (surprise or request to repeat)",
              "Standalone 'Hè?': what, huh; surprise or asking to repeat.", "Hè? as a separate utterance", "huh? / what?", "medium",
              "Rare in my data; unsure how much to distinguish it from the relief use."),
            f("hè.relief_annoyance", "particle", "Relief / annoyance (hè, hè!)",
              "Interjection at the start: relief ('hè, lekker') or exasperation.", "Hè, ...; hè hè", "phew / ugh", "medium",
              "Rare in my data."),
            other("hè"),
        ],
    },
}


def main():
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(yaml.safe_dump(INVENTORY, allow_unicode=True, sort_keys=False, width=120), encoding="utf-8")
    n = sum(len(v["functions"]) for v in INVENTORY.values())
    print(f"{len(INVENTORY)} particles, {n} functions -> {OUT}")


if __name__ == "__main__":
    main()
