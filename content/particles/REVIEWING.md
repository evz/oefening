# Reviewing the modal-particle data

Thank you for reviewing. This file explains what the data is for, what to check, and how to write corrections so they can be
applied quickly.

## What this is for

A Dutch learning site teaches modal and discourse particles (*even, eens, maar, toch, wel, nou, hoor, gewoon, eigenlijk, hè*).
Each practice item is a real Dutch sentence in which one of these words is used, labeled with the **function** the word has in
that sentence ("softener", "impatience", "tag asking for agreement", ...). The labels do two jobs:

1. They are the answer key for the exercises (learners are asked "what does the particle do here?").
2. They are the reference against which a local language model is tested before it labels thousands more sentences.

So a wrong label does double damage. Your judgment is the ground truth. Please treat the drafted labels as suggestions.

## The files

| file | what it is |
|---|---|
| `inventory.csv` | The list of functions: for each particle, what it adds, typical cues, English rendering. Review the **definitions**. |
| `gold*.csv` | Example sentences with a drafted label. Review each **label, note, sentence and translation**. |

Each row is one (sentence, particle) pair. If a sentence contains two particles it appears twice; judge only the word in the
`particle` column.

### Columns in the gold files

| column | meaning |
|---|---|
| `id` | do not change |
| `particle` | the word to judge |
| `sentence`, `translation` | the Dutch sentence and its English translation (the translation may be empty) |
| `function` | the drafted label. Ids look like `toch.urge`; the definitions are in `inventory.csv` |
| `note` | one line saying what the particle adds in this sentence |
| `confidence`, `why_unsure` | how sure the drafter was, and why not |
| `source` | where the sentence comes from (`tatoeba:…`, `cv:…`, or `claude-written` for invented sentences) |
| `status` / `review` | `candidate`, `claude-written`, `new`, `confirmed`, `changed` |
| `reviewer_correction` | **the only column you fill in** |

Please do not edit any other column. Keep the row order and the `id`s.

## What to check, for every row

1. **Is the label right?** Does `function` describe what the particle does here? Use the tests below when two functions look possible.
2. **Is the note right?** It should be true and short. If the label is right but the note is misleading, say so.
3. **Is the Dutch natural and grammatical?** Some sentences come from non-native contributors or are slightly anglicized. A sentence
   we would teach from should sound like something a Dutch speaker could say. Also note Belgian Dutch (Flemish) forms if you see them;
   the site prefers Netherlands Dutch.
4. **Is the English translation faithful?** Check especially the polarity (negative/positive) and tense. Translations often drop the particle;
   that is fine, but a wrong meaning is not.
5. **Is it a near-duplicate** of another row (same sentence with minor changes)? Duplicates inflate the test results.
6. **Is it ambiguous?** Written text hides stress and intonation. If the label depends on how it is said, give the best default and
   say that it is prosody-dependent.

For `claude-written` rows the sentence itself was invented by the drafter. These need extra care: if the Dutch is unnatural, correct it or
say REPLACE.

## How to write `reviewer_correction`

Start with one of these verdicts, then ` | ` and a short reason. Leave the cell **empty** if you agree and have nothing to add.
(Empty means "confirmed".)

| write | when |
|---|---|
| `KEEP (function.id) \| reason` | The label is right and you want to say why (optional, useful for hard cases) |
| `CHANGE -> function.id \| reason` | The label is wrong. Use the exact id from `inventory.csv` |
| `FLAG (type) \| KEEP (function.id) \| detail` | The label is right but something else is wrong with the row |
| `FLAG (type) \| CHANGE -> function.id \| detail` | Both |
| `REPLACE \| reason` | The sentence should not be used at all (ungrammatical, offensive, a duplicate, impossible to label) |

Flag types: `ungrammatical`, `unnatural`, `translation`, `belgian`, `duplicate`, `ambiguous`, `note`, `other`.

Examples:

```
CHANGE -> eigenlijk.reveal | A binary fact ('I have no gun') is not gradable, so this is not a hedge.
FLAG (translation) | KEEP (toch.confirm_tag) | The English has the opposite polarity: "They don't have a son, do they?"
FLAG (ungrammatical) | KEEP (eens.impatient) | Natural Dutch would be 'Stop eens met in mij te geloven'. Consider replacing.
FLAG (ambiguous) | KEEP (wel.contrast) | Stressed 'wél' = contrast; unstressed = moderate_concession. Contrast is the best default.
REPLACE | Near-duplicate of tatoeba:1473114.
```

If you think the **function inventory** is wrong (two functions should be merged, one should be split, a function is missing), say that
in the row where you noticed it, starting with `INVENTORY |`, and put the full proposal in `inventory.csv` as well.

## Reviewing `inventory.csv`

One row per function. In `reviewer_correction` use `KEEP`, `FIX DESCRIPTION`, `FIX CUES`, `SHARPEN`, `MERGE WITH <id>`,
`SPLIT`, or `DELETE`, followed by ` | ` and the new text or reason. Check in particular:

- Is the description true, and not too broad or too narrow?
- Are the **cues** surface features a learner could actually look for (words, position, sentence type)?
- Where two functions are easy to confuse, is there a clear boundary? If not, propose a test.

## Boundary tests already agreed

Use these so decisions stay consistent across rows.

- **even.softener vs even.short_time:** the temporal adverb can be stressed or degree-modified (*heel even, voor even, even later*);
  the particle cannot take *heel*. Softener = speech act (request, imperative, refusal, first-person announcement, signposting such as
  *Ik wijs nog even op ...*). Third-person narration of a brief event = short_time.
- **maar.go_ahead vs maar.resigned:** go_ahead is **hearer-directed** (permission, encouragement, casual order, challenge). Resigned is
  the **speaker settling** for something (*dan ... maar, laten we maar ..., laat ze maar kletsen, laat maar*).
- **toch.confirm_tag vs toch.surely_obvious:** an epistemic check ("right?") is confirm_tag and may expect yes or no. A rhetorical protest or
  pushing back ("surely that's not fair!", also positive reminders like *Dat weet je toch!*) is surely_obvious.
- **wel.contrast vs wel.moderate_concession vs wel.reassure_suppose:** contrast is *stressed* wél and denies a negation ("I DID warn them").
  Moderate concession is unstressed and hedges or concedes ("quite / to some extent"). Reassure_suppose is unstressed epistemic or
  reassuring ("it'll be fine", "may well", "kunt u wel vergeten").
- **nou:** sentence-initial *Nou* with verb inversion (*Nou zijn we ...*) is now_temporal; *Nou, ik ...* is well_opener. Embedded and direct
  questions that sound pressing or exasperated are pressing_question; declarative *nou net/juist* and wish-intensifying *nou maar* are emphasis.
- **hoor:** final *hoor* means "take note, I mean it". The functions classify the host speech act: warm assertions, offers and reassurances
  (including negative ones like *niet nodig hoor*) = assert_reassure; action-oriented warnings, conditional consequences, insistent
  reminders = warn_remind; defending oneself or correcting an assumption = protest_correct.
- **gewoon.just_simply vs gewoon.plainly_really:** just_simply downplays ("just / only / simply, no fuss"); plainly_really insists
  ("plainly / downright / flat-out"; *gewoon niet goed genoeg*, *gewoon de max*).
- **eigenlijk.hedge vs eigenlijk.reveal:** hedge softens a refusal, lack or obligation ("not really"; gradable negatives); reveal corrects an
  assumption or discloses a candid or binary fact ("in fact / contrary to appearances").
- **hè:** tag_agree is sentence-final *..., hè?*; huh_what is a standalone rising *Hè?*; relief_annoyance is a falling sentence-initial *Hè, ...*.

## What not to worry about

- You do not need to review every row exhaustively in one sitting. A reviewed row that is empty counts as confirmed, so
  please only leave a cell empty if you actually checked it.
- You do not need to fix the Dutch yourself. A flag with a short reason is enough; the row will be replaced or corrected here.
- If you are unsure, say so (`FLAG (ambiguous)`) rather than guessing. An honest "can't tell from the text" is more useful than a confident guess.

## Returning your work

Save the file next to the original with `_reviewed` added to the name (for example `gold_missing_for_review.csv` becomes
`gold_missing_reviewed.csv`). Keep the column headers and the UTF-8 encoding.

## Reviewing `sets_for_review.csv` (the "which version?" questions)

These are multiple-choice questions for the exercise. Each **set** is one sentence frame in 3-5 versions (one plain, the others each with a
different particle). Each **question** describes a nuance ("Which version invites the listener to agree?") and names the version that carries
it. The learner sees the question plus up to four of the versions, so every wrong answer is another particle, not just "no particle".

One row = one question. Columns:

| column | meaning |
|---|---|
| `id` | set id and question number (do not change) |
| `question` | the nuance the learner is asked about |
| `correct_version` | the version the exercise treats as the right answer |
| `correct_function` | the function id that version demonstrates (see `inventory.csv`) |
| `all_versions` | every version of the frame with a short gloss of its meaning, separated by `\|\|` |
| `explanation` | what the learner is told after answering |
| `confidence`, `why_unsure` | the drafter's doubt, if any |
| `reviewer_correction` | **the only column you fill in** |

For each row check:

1. **Is the stated answer right?** Does `correct_version` really carry the nuance in `question`?
2. **Is the question fair?** Could another version in `all_versions` also be a defensible answer? If yes, the learner can pick it and
   be marked wrong, so flag it (`FLAG (ambiguous)`) and say which version competes. This is the most important check.
3. **Is every version natural Dutch?** A wrong answer that nobody would ever say teaches nothing. Flag any that sound off.
4. **Are the glosses and the explanation accurate?**

Use the same verdicts as everywhere else:

```
KEEP | fine
CHANGE -> <version text or its function id> | the nuance belongs to a different version
FLAG (ambiguous) | KEEP | 'Probeer het maar' and 'Probeer het gewoon' can both be read as encouragement here
FLAG (unnatural) | KEEP | 'Kom nou hier' is odd without a continuation
REPLACE | question cannot be answered unambiguously; drop it
```

Leave the cell empty only if you actually checked the row and agree.
