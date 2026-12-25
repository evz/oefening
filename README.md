# Oefening

Static Dutch drill site (React + Vite + TypeScript). No backend: progress is stored in `localStorage`, so it can be hosted on GitHub Pages.

Exercises: vocabulary flashcards (NL⇄EN, de/het included), conjugation grids for present / simple past / perfect (verbs unlock once answered correctly in vocabulary), fill-the-gap sentences for separable verbs, and phrase flashcards.

## Develop

```
npm install
npm run dev      # http://localhost:5173/oefening/
npm test
npm run build    # outputs dist/, served under the /oefening/ base path
```

The site is deployed by `.github/workflows/deploy.yml` on pushes to `main` (enable Pages → "GitHub Actions" in the repo settings). If the repo name is not `oefening`, change `base` in `vite.config.ts`.

## Rebuilding the data

`public/data/*.json` is committed, so the app builds without any of this. To regenerate it:

```
python3 -m venv .venv && .venv/bin/pip install pdfplumber pyyaml
.venv/bin/python scripts/extract_glossary.py <book-pdf-dir>   # word list -> data/private/glossary.csv
.venv/bin/python scripts/fetch_open_data.py                    # kaikki.org + Tatoeba -> data/raw/ (~380 MB)
.venv/bin/python scripts/build_vocab.py                        # -> public/data/vocab.json, data/private/review.md
.venv/bin/python scripts/build_phrases.py                      # -> public/data/phrases.json
.venv/bin/python scripts/build_separable.py                    # -> public/data/separable.json (gap-fill sentences)
.venv/bin/python scripts/particles/build_particles.py          # -> public/data/particles.json (modal particles; see content/particles/)
```

## Conversational corpus (NPO subtitles)

`scripts/npo/` builds a tagged sentence corpus from the TT888 subtitles of the series in `content/npo/series.yaml` (Flikken Maastricht and Flikken Rotterdam; ~195 episodes have subtitles, ~140k sentences):

```
python3 scripts/npo/fetch_subtitles.py   # NPO Start episode lists + POMS subtitles route -> data/raw/npo/ (cached; rerun is free)
python3 scripts/npo/build_corpus.py      # clean + split into sentences -> data/private/npo_corpus.jsonl
python3 scripts/npo/tag_corpus.py        # add tags (below), in place
```

Each row has `id` (`npo:<MID>:<cue>`), `text`, episode info, `speaker` (only when the subtitle labels one, mostly off-screen voices), `prev`/`next` ids for context and `tags`. Builders filter on tags instead of re-parsing: `particle:<p>`, `sep:<verb id>`, `vocab:<id>`, `form:question|imperative|exclamation|statement`, `len:short|medium|long`, `chunk` (short and recurring in 3+ episodes: a phrase-card candidate), and the quality flags `q:fragment|ellipsis|name_heavy|long` (skip these). `build_pool.py` already feeds the clean `particle:*` rows into the modal-particle labeling pipeline (`dialect: "nl-tv"`).

The subtitles are © AVROTROS / NPO, not open data. They stay in git-ignored folders; only single sentences that an exercise ships are published, each with `src: "npo:<MID>:<cue>"`. A builder that ships such sentences must call `write_sources(srcs)` from `scripts/npo/common.py`, which writes `public/data/sources.json` (show, season, episode, title) so the app can show the credit (`src/data/credit.ts`, `src/exercises/Credit.tsx`).

`data/raw/` and `data/private/` are git-ignored. The book is used only to choose the words and their de/het; translations, examples and conjugations come from Wiktionary (CC BY-SA), Tatoeba (CC BY 2.0 FR) and the Wikivoyage phrasebook (CC BY-SA). Example sentences prefer Tatoeba's `Dutch - Netherlands`-tagged and reviewed (`OK`) sentences over Flemish ones; proverbs, idioms and quotes are never used as word examples. Hand fixes live in `scripts/overrides.yaml`; check `data/private/review.md` after a rebuild.

## Modal particles

`content/particles/` holds the reviewed source data: `inventory.yaml` (functions per particle), `gold.csv` (labeled example sentences), `pairs.yaml` (minimal pairs).
`REVIEWING.md` explains how reviewers correct them. `scripts/particles/` has the candidate pool, the labeling pipeline (local Ollama model) and the builders.
Progress in this exercise is tracked per particle function (not per sentence), so a missed concept returns with a different sentence.

Examples come in two kinds. Human-reviewed ones (`gold.csv`) are shown everywhere. Auto-labeled ones (about 3,400, `merge_bulk_examples.py`) were labeled by a local model (qwen4) and only the group it was confident about is used (97% label-correct in a blind review of 68 rows); they are marked `reviewed: false`, tagged "auto-labeled" in the app, and left out of the Learn pages. The three `wel` functions that depend on spoken stress use reviewed examples only. `build_particles.py --no-bulk` builds the data without the auto-labeled examples.

## Session ordering

Shared by all exercises (`src/session/buildSession.ts`): last answer wrong (most misses first) → right but fewer than 5 times (fewest first) → unseen (random) → retired (random). First session is fully random. Vocab/phrases: 50 items; conjugation: 10 verbs. An item is "retired" (and counted as mastered on the home tiles) after 5 correct answers; modal-particle skills use 3, because each correct answer comes on a different sentence (`src/session/mastery.ts`).
