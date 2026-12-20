#!/usr/bin/env python3
"""One-off: write content/particles/gold.csv (first draft of labels by Claude, to be reviewed).

Each row: (sentence id, function, confidence, why_unsure, note). Text and translation come from data/private/particle_pool.jsonl.
After review gold.csv is the source of truth; edit that, not this script.
"""
import csv
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent.parent
POOL = ROOT / "data" / "private" / "particle_pool.jsonl"
OUT = ROOT / "content" / "particles" / "gold.csv"

H, M, L = "high", "medium", "low"

# fmt: off
LABELS = {
"even": [
 ("tatoeba:9735589", "even.softener", H, "", "Makes the request small and casual: could you just turn around."),
 ("tatoeba:4584349", "even.short_time", M, "Mixed with 'wel' (no problem); could also read as softener.", "He will wait a little while; 'wel' adds 'no problem'."),
 ("tatoeba:11018406", "even.softener", M, "Statement, not a request; 'just popped by'.", "Presents the visit as a quick casual drop-in: just came to say hello."),
 ("tatoeba:1018210", "even.softener", M, "Announcement; could be short_time.", "Announces something small and quick: I just have to make a phone call."),
 ("tatoeba:1483012", "even.softener", H, "", "Softens the request for help: help me with this quickly."),
 ("tatoeba:14000156", "even.softener", H, "", "Makes the request light: could you just repeat that."),
 ("tatoeba:10665937", "even.short_time", H, "", "'nog even' = a little longer: the length of time is the point."),
 ("tatoeba:1400239", "even.equal", H, "", "even + adjective = equally tall; no particle."),
 ("tatoeba:13624759", "even.softener", M, "Announcement; boundary with short_time.", "Plays the break down as small: I'll just take a break."),
 ("tatoeba:3039323", "even.short_time", M, "'eens heel even' stacks three softeners.", "'heel even' stresses how short the wait is: just a minute."),
 ("tatoeba:11794997", "even.softener", H, "", "Polite instruction made light: wait outside for a moment."),
 ("cv:35481", "even.softener", M, "Formal register; the speaker is 'just' adding one point.", "Presents one more point as brief and unimposing: let me just add."),
 ("tatoeba:4506753", "even.softener", M, "'maar even' plus a stated duration.", "Together with 'maar' it keeps the instruction light: just introduce yourself briefly."),
 ("cv:44048", "even.softener", M, "'nog even' here is 'just one more thing'.", "Introduces a small addition: one more little thing about ..."),
 ("tatoeba:3660499", "even.softener", H, "", "Polite request made light: may I park here for a moment."),
 ("cv:46185", "even.softener", M, "Formal register.", "Softens 'I want to address these measures': a brief, casual-sounding intention."),
],
"eens": [
 ("tatoeba:3508706", "eens.ever_sometime", H, "", "'ooit al eens' = ever (at any time) in a question."),
 ("tatoeba:5929886", "eens.ever_sometime", M, "'Once, formerly' rather than 'ever'.", "'eens was' = used to be, at some time in the past."),
 ("tatoeba:12332747", "eens.invite_soften", H, "", "Makes the command a friendly invitation: go on, tell me."),
 ("tatoeba:12330098", "eens.invite_soften", H, "", "Invites attention casually: just look what I caught."),
 ("tatoeba:11525174", "eens.agree", H, "", "'het eens zijn' = to agree; fixed expression."),
 ("tatoeba:11521347", "eens.impatient", M, "Mild urging rather than impatience.", "'toch eens' urges: why don't you go and find her."),
 ("tatoeba:11529545", "eens.impatient", H, "", "'nou toch eens' = come on, finally make a decision."),
 ("tatoeba:844392", "eens.again", H, "", "'nog eens' = once more."),
 ("tatoeba:5808142", "eens.not_even", H, "", "'niet eens' = not even; extreme case."),
 ("tatoeba:823562", "eens.ever_sometime", H, "", "'er was eens' = once upon a time."),
 ("tatoeba:11263893", "eens.impatient", M, "Could be a plain invitation.", "'Stop eens' = stop (already): mild reproach."),
 ("cv:40147", "eens.invite_soften", H, "", "'laten we eens ...' = let's (just) take a look."),
 ("tatoeba:11791733", "eens.invite_soften", M, "'maar eens' = might as well try it once.", "Frames tasting it as a small thing to try once."),
 ("cv:30137", "eens.impatient", M, "'eindelijk eens' = finally for once.", "'eindelijk eens' adds mild reproach: it is about time."),
 ("tatoeba:8770877", "eens.again", H, "", "'nog eens' = once more."),
 ("cv:1759", "eens.agree", H, "", "'het ... mee eens zijn' = to agree."),
 ("cv:1664", "eens.invite_soften", M, "Formal imperative, might be pointed.", "Formal request to just have a look at other groups."),
 ("tatoeba:9306579", "eens.invite_soften", H, "", "Casual request: go and check."),
],
"maar": [
 ("tatoeba:10694968", "maar.resigned", M, "Overlaps with go_ahead.", "Don't mind them: let them talk."),
 ("tatoeba:3618335", "maar.go_ahead", H, "", "Permission/encouragement: just go to your room."),
 ("tatoeba:1473302", "maar.keep_on", H, "", "'bleef maar praten' = kept on talking."),
 ("tatoeba:1307291", "maar.go_ahead", M, "A casual order may be its own function.", "Casual 'just give me ...' when ordering."),
 ("tatoeba:7885999", "maar.only_small", H, "", "'maar koffie' = only coffee; plays it down."),
 ("tatoeba:12378308", "maar.go_ahead", L, "Could be resigned: 'let us worry about that'.", "'laten we maar' = let's just."),
 ("tatoeba:14053050", "maar.go_ahead", M, "Challenge more than permission.", "Pushes the listener: come on, just admit it."),
 ("tatoeba:11374015", "maar.only_small", H, "", "'maar een beetje' = only a little."),
 ("tatoeba:12146737", "maar.only_small", H, "", "'alleen maar' = only/just."),
 ("tatoeba:10634677", "maar.keep_on", H, "", "'altijd maar klagen' = complain all the time."),
 ("tatoeba:8434519", "maar.go_ahead", H, "", "Encouragement: go ahead and use your imagination."),
 ("tatoeba:4548195", "maar.only_small", H, "", "'maar één' = only one."),
 ("cv:20826", "maar.keep_on", H, "", "'zo maar door' = on and on."),
 ("tatoeba:7484952", "maar.go_ahead", M, "Challenge/'bring it on'.", "Encourages: let the money come."),
 ("tatoeba:8253455", "maar.resigned", M, "", "We'll just go without you; settling for it."),
 ("tatoeba:4943456", "maar.if_only", H, "", "'Was je ... maar eerder gekomen' = if only you had come earlier."),
],
"toch": [
 ("tatoeba:9806594", "toch.surely_obvious", M, "Mixed with 'echt'; protest.", "'toch echt' protests: surely I can't just leave like that."),
 ("tatoeba:9716312", "toch.surely_obvious", H, "", "Appeals to the obvious: you can't possibly believe that."),
 ("tatoeba:13757359", "toch.wh_exclaim", H, "", "'Wat ... toch' = what a sweetheart she was."),
 ("tatoeba:8266012", "toch.confirm_tag", H, "", "Expects 'no, they don't': a request for confirmation."),
 ("tatoeba:11529511", "toch.confirm_tag", H, "", "Expects 'yes': you do remember me."),
 ("tatoeba:9325615", "toch.wh_exclaim", H, "", "'Hoe ... toch' = how could they be so cruel."),
 ("tatoeba:7645203", "toch.confirm_tag", H, "", "Tag 'toch?' = isn't he."),
 ("tatoeba:2358251", "toch.nevertheless", H, "", "'toch doen' = do it anyway."),
 ("tatoeba:9748926", "toch.confirm_tag", H, "", "Tag 'toch?' = isn't she."),
 ("tatoeba:8725578", "toch.surely_obvious", H, "", "Objects: surely that's not fair."),
 ("tatoeba:4474982", "toch.nevertheless", H, "", "'en toch' = and yet."),
 ("cv:41403", "toch.urge", M, "Formal register.", "Appeal: let us not be overconfident."),
 ("cv:24532", "toch.nevertheless", M, "'toch weer' = after all, again.", "Contrary to hopes: after all the violence flared up again."),
 ("tatoeba:1819595", "toch.urge", H, "", "Urging/reproach: don't be so reckless."),
 ("cv:48315", "toch.nevertheless", H, "", "Sentence-initial 'Toch' = yet / still."),
 ("tatoeba:4508230", "toch.wh_exclaim", H, "", "'waarom ... toch' = why on earth."),
 ("cv:48899", "toch.surely_obvious", H, "", "Rhetorical: surely you don't think we're mad."),
 ("cv:10288", "toch.nevertheless", M, "'toch nog eens' = still, after all.", "Emphasises that the speaker still wants to stress this point."),
],
"wel": [
 ("tatoeba:11508102", "wel.set_phrase", H, "", "'wel eens' = ever."),
 ("tatoeba:11515743", "wel.contrast", H, "", "Stresses that I did try to warn them (despite what you may think)."),
 ("tatoeba:14112468", "wel.set_phrase", H, "", "'dank je wel' = thank you."),
 ("tatoeba:9526843", "wel.of_wel_tag", H, "", "Tag after a negative statement."),
 ("tatoeba:12394817", "wel.would_like", H, "", "'zou wel ... lusten' = I wouldn't mind a beer."),
 ("tatoeba:9818901", "wel.reassure_suppose", H, "", "Reassuring supposition: it will be fine."),
 ("tatoeba:11524386", "wel.set_phrase", H, "", "'wel eens' = ever/sometimes."),
 ("tatoeba:10784089", "wel.reassure_suppose", M, "'might well' nuance.", "Hopeful supposition: we may well find something."),
 ("tatoeba:11518553", "wel.reassure_suppose", H, "", "'I'll do it later, don't worry.'"),
 ("tatoeba:10733493", "wel.of_wel_tag", H, "", "Tag after a negative statement."),
 ("tatoeba:2676761", "wel.other", M, "Sentence-initial 'wel' = well.", "Discourse 'well' at the start; not the usual particle."),
 ("tatoeba:3616592", "wel.moderate_concession", M, "", "'Kan wel even duren' = it may well take a while: a concession and mild warning."),
 ("cv:43915", "wel.contrast", H, "", "'maar wel' = but it IS important."),
 ("tatoeba:4656777", "wel.moderate_concession", H, "", "'Ergens ... wel' = in a way I do agree."),
 ("tatoeba:4146685", "wel.contrast", L, "Could be concession.", "Affirms that I do miss it."),
 ("cv:23613", "wel.moderate_concession", L, "'toch wel' stacked.", "'Toch wel genoeg' = surely quite enough."),
 ("cv:20065", "wel.other", L, "Ironic: 'you may as well forget it'.", "Emphasises the speaker's certainty; ironic."),
 ("cv:35798", "wel.contrast", M, "", "'echter wel' = however I do want to."),
 ("cv:41453", "wel.contrast", H, "", "Stressed 'wel': but it DOES matter to me."),
],
"nou": [
 ("tatoeba:5404210", "nou.emphasis", M, "Could be pressing_question (embedded).", "Pointed 'what is it actually that you find so interesting'."),
 ("tatoeba:9142212", "nou.well_opener", H, "", "'Nou,' = well, answering."),
 ("tatoeba:9713921", "nou.pressing_question", H, "", "'Wat is dat nou weer?' = what on earth is that now?"),
 ("tatoeba:3633523", "nou.pressing_question", H, "", "Rhetorical: who ever listens to him? (nobody)."),
 ("tatoeba:4943420", "nou.impatient", H, "", "'Wil je nou ... of niet' = make up your mind."),
 ("tatoeba:11514780", "nou.pressing_question", H, "", "Rhetorical: what do I know about it? (nothing)."),
 ("tatoeba:1473340", "nou.well_opener", H, "", "'Nou, laten we gaan' = well, let's go."),
 ("tatoeba:3552356", "nou.nou_ja", H, "", "'Nou ja' = oh well."),
 ("tatoeba:4559240", "nou.pressing_question", M, "A real question with pressure.", "Pushes for an answer: which really matters more."),
 ("tatoeba:11835489", "nou.well_opener", H, "", "'Nou,' = well, (objecting)."),
 ("tatoeba:10336566", "nou.pressing_question", H, "", "Rhetorical: what do I care?"),
 ("tatoeba:9819025", "nou.well_opener", H, "", "'Nou,' = well, ..."),
 ("tatoeba:11028702", "nou.pressing_question", M, "Yes/no question, not wh-.", "Rhetorical: do you really think I care? (no)."),
 ("tatoeba:3535399", "nou.now_temporal", M, "", "'Nou' = now (colloquial nu): now we're in trouble."),
 ("cv:8002", "nou.emphasis", H, "", "'nou net' = precisely."),
 ("cv:39436", "nou.impatient", H, "", "'Kom nou' = come on."),
 ("tatoeba:12967899", "nou.pressing_question", H, "", "'Hoe kom je daar nou bij?' = how on earth did you get that idea?"),
 ("tatoeba:8228522", "nou.impatient", H, "", "'Doe nou niet zo vervelend!' = stop being so annoying."),
 ("tatoeba:13319028", "nou.pressing_question", M, "Could be a genuine question.", "'so, what do you think of it?'"),
 ("cv:44170", "nou.well_opener", H, "", "'Nou,' = well, ..."),
],
"hoor": [
 ("tatoeba:7998973", "hoor.verb", H, "", "'hoor' = hear (ik hoor)."),
 ("tatoeba:6003636", "hoor.assert_reassure", H, "", "Friendly emphasis: my cat IS cute, you know."),
 ("tatoeba:424530", "hoor.assert_reassure", H, "", "Friendly: keep the change, really."),
 ("tatoeba:6045388", "hoor.warn_remind", M, "Reminder with a gentle tone.", "Reminds: do tell me if you get sleepy."),
 ("tatoeba:10332202", "hoor.assert_reassure", H, "", "Reassures: I really don't mind doing the dishes."),
 ("tatoeba:6727784", "hoor.verb", H, "", "'Hoor me aan' = listen to me (verb)."),
 ("tatoeba:13852142", "hoor.assert_reassure", M, "Consoling, 'you know'.", "Gentle emphasis: even perfectionists make mistakes."),
 ("tatoeba:6572962", "hoor.warn_remind", H, "", "Insistent reminder: tell no one."),
 ("tatoeba:1657478", "hoor.verb", H, "", "'hoor' = hear."),
 ("tatoeba:12993229", "hoor.warn_remind", M, "Could be assert.", "Insists: the girl has to sleep."),
 ("tatoeba:643375", "hoor.assert_reassure", H, "", "Reassures/informs: I'm just popping out, back soon."),
 ("tatoeba:12216969", "hoor.assert_reassure", M, "Emphatic admiration.", "Emphatic assertion: you've got some nerve."),
 ("tatoeba:7915728", "hoor.verb", H, "", "'hoor' = hear."),
 ("tatoeba:4507068", "hoor.verb", H, "", "'hoor te voelen' = ought to feel (horen = ought)."),
 ("tatoeba:6058069", "hoor.warn_remind", H, "", "Warns: Santa won't come."),
 ("tatoeba:5978486", "hoor.protest_correct", H, "", "Gentle protest: it's not my fault, you know."),
 ("tatoeba:11046342", "hoor.assert_reassure", H, "", "Reassures: you can use 'je', really."),
 ("tatoeba:4460924", "hoor.protest_correct", H, "", "Corrects an assumption: it isn't raining, you know."),
 ("tatoeba:6389594", "hoor.assert_reassure", M, "Could be gentle correction.", "Reassures: no need to apologise."),
 ("tatoeba:6093110", "hoor.warn_remind", M, "", "Prompts: the light has turned green!"),
 ("tatoeba:6061425", "hoor.warn_remind", H, "", "Warns: we'll be late if we don't hurry."),
 ("tatoeba:3266121", "hoor.verb", H, "", "'hoor vertellen' = hear (someone) tell."),
],
"gewoon": [
 ("tatoeba:6059567", "gewoon.plainly_really", M, "", "Judgment: for me it's simply noise."),
 ("tatoeba:10751035", "gewoon.just_simply", H, "", "'I just wanted to tell you'."),
 ("tatoeba:13328871", "gewoon.plainly_really", H, "", "Emphatic: you are simply the best."),
 ("tatoeba:4570180", "gewoon.just_simply", H, "", "'Just tell us.'"),
 ("tatoeba:10891245", "gewoon.just_simply", H, "", "'Just do what I tell you.'"),
 ("tatoeba:2337757", "gewoon.just_simply", H, "", "'meer dan gewoon vrienden' = more than just friends."),
 ("tatoeba:10731537", "gewoon.just_simply", H, "", "'Just pretend ...'."),
 ("tatoeba:10321804", "gewoon.just_simply", H, "", "'Why don't I just ask them?'"),
 ("tatoeba:12116657", "gewoon.just_simply", H, "", "'I just want a bottle of water.'"),
 ("tatoeba:14049741", "gewoon.just_simply", H, "", "'I just don't want you to misunderstand.'"),
 ("tatoeba:10749045", "gewoon.just_simply", M, "'mere' versus 'plain fact'.", "'Het is gewoon een ...' = it's just a pun."),
 ("cv:38658", "gewoon.plainly_really", M, "", "The repression just goes on: plain fact."),
 ("cv:7335", "gewoon.plainly_really", H, "", "'Dat is gewoon niet goed genoeg!' = that's simply not good enough."),
 ("cv:27623", "gewoon.ordinary", H, "", "'heel gewoon' = very ordinary."),
 ("cv:17467", "gewoon.plainly_really", H, "", "Strong judgment: this is plainly a farce."),
 ("tatoeba:9031646", "gewoon.just_simply", M, "", "'Hij staat er gewoon' = he's just standing there."),
 ("tatoeba:4578443", "gewoon.just_simply", H, "", "'Let's just begin.'"),
 ("tatoeba:880023", "gewoon.just_simply", H, "", "'Just pick three books.'"),
],
"eigenlijk": [
 ("tatoeba:4235464", "eigenlijk.question_anyway", H, "", "'Hoe oud ben jij eigenlijk?' = how old are you anyway?"),
 ("tatoeba:12085361", "eigenlijk.reveal", H, "", "Corrects what it seems to be: actually rice pudding."),
 ("tatoeba:10783679", "eigenlijk.reveal", H, "", "Reveals the truth: he did it to himself."),
 ("tatoeba:1473114", "eigenlijk.hedge", M, "", "'Eigenlijk zou ik ... moeten' = really I should ..., but."),
 ("tatoeba:10738551", "eigenlijk.reveal", H, "", "Actually, Tom didn't do it alone."),
 ("tatoeba:11228100", "eigenlijk.reveal", M, "", "Sets up the real point: actually, this project needs everyone."),
 ("tatoeba:8232488", "eigenlijk.hedge", H, "", "'Ik hoef eigenlijk niet' = I don't really need to."),
 ("tatoeba:11507975", "eigenlijk.reveal", H, "", "Contradicts an assumption: as a matter of fact I enjoy it."),
 ("tatoeba:13787889", "eigenlijk.hedge", M, "", "'Weten eigenlijk niks' = really know nothing."),
 ("tatoeba:12587823", "eigenlijk.question_anyway", H, "", "'Wat wil je eigenlijk?' = what do you actually want?"),
 ("tatoeba:10044089", "eigenlijk.question_anyway", H, "", "'Wie bent u eigenlijk?' = who are you, anyway?"),
 ("tatoeba:10186535", "eigenlijk.reveal", H, "", "Confession: I never actually liked you."),
 ("cv:52413", "eigenlijk.question_anyway", H, "", "'Wat is er eigenlijk mis met ...?' = what's actually wrong with it?"),
 ("cv:17406", "eigenlijk.reveal", M, "", "'eigenlijk meer dan verwacht' = in fact more than expected."),
 ("cv:33679", "eigenlijk.reveal", M, "", "Admission: actually I hear less and less about it."),
 ("cv:51264", "eigenlijk.question_anyway", H, "", "'nu eigenlijk' = what has all this actually led to?"),
],
"hè": [
 ("tatoeba:4570144", "hè.tag_agree", H, "", "Tag: invites agreement."),
 ("tatoeba:11759414", "hè.tag_agree", H, "", "Tag: invites agreement."),
 ("tatoeba:12258398", "hè.tag_agree", H, "", "Tag after a negative statement."),
 ("tatoeba:9732753", "hè.tag_agree", H, "", "Tag after a negative statement."),
 ("tatoeba:10737658", "hè.tag_agree", H, "", "Tag: invites agreement."),
 ("tatoeba:10004026", "hè.tag_agree", H, "", "Tag: invites agreement."),
 ("tatoeba:916256", "hè.tag_agree", H, "", "Tag after a negative statement."),
 ("tatoeba:10731644", "hè.tag_agree", H, "", "Tag: invites agreement."),
 ("tatoeba:10735320", "hè.tag_agree", H, "", "Tag: invites agreement."),
 ("tatoeba:11135630", "hè.tag_agree", H, "", "Tag: 'you trust me, don't you?'"),
 ("tatoeba:394909", "hè.tag_agree", H, "", "Tag without a comma; same function."),
 ("tatoeba:11551445", "hè.huh_what", H, "", "'Hè?' as a separate utterance = huh?"),
],
}
# fmt: on


def main():
    pool = {}
    for line in POOL.read_text(encoding="utf-8").splitlines():
        r = json.loads(line)
        pool[r["id"]] = r
    inv = __import__("yaml").safe_load((ROOT / "content" / "particles" / "inventory.yaml").read_text(encoding="utf-8"))
    valid = {fn["id"] for p in inv.values() for fn in p["functions"]}

    rows = []
    for particle, items in LABELS.items():
        for i, (sid, function, conf, why, note) in enumerate(items):
            key = f"{sid}:{particle}"
            if key not in pool:
                sys.exit(f"missing in pool: {key}")
            if function not in valid:
                sys.exit(f"unknown function {function}")
            r = pool[key]
            rows.append({
                "id": key, "particle": particle, "sentence": r["text"], "translation": r["translation"] or "",
                "function": function, "note": note, "confidence": conf, "why_unsure": why,
                "split": "test" if i % 5 in (1, 3) else "train",
                "source": r["src"], "reviewer_correction": "",
            })
    OUT.parent.mkdir(parents=True, exist_ok=True)
    with OUT.open("w", newline="", encoding="utf-8-sig") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)
    from collections import Counter
    print(len(rows), "gold rows ->", OUT)
    print("split:", dict(Counter(r["split"] for r in rows)), "| confidence:", dict(Counter(r["confidence"] for r in rows)))
    print("functions used:", len({r["function"] for r in rows}), "of", len(valid))


if __name__ == "__main__":
    main()
