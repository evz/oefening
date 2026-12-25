"""Shared paths and helpers for the NPO subtitle corpus (see scripts/npo/README in the main README)."""
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent.parent
RAW = ROOT / "data" / "raw" / "npo"
PRIV = ROOT / "data" / "private"
CORPUS = PRIV / "npo_corpus.jsonl"
SOURCES = ROOT / "public" / "data" / "sources.json"
TOKEN = re.compile(r"[\wèéëïöüáàâê']+")


def load_corpus():
    with CORPUS.open(encoding="utf-8") as f:
        return [json.loads(line) for line in f]


def write_sources(srcs):
    """Write public/data/sources.json for the NPO utterances actually shipped.

    srcs: iterable of 'npo:<MID>:<cue>' strings (or bare MIDs). Only the episodes behind them are listed, as
    {MID: {show, season, episode, title, broadcaster}}; the frontend resolves credits from this (src/data/credit.ts).
    """
    mids = {s.split(":")[1] if s.startswith("npo:") else s for s in srcs}
    episodes = {e["mid"]: e for e in json.loads((RAW / "episodes.json").read_text(encoding="utf-8"))}
    out = {m: {k: episodes[m][k] for k in ("show", "season", "episode", "title", "broadcaster")} for m in sorted(mids)}
    SOURCES.parent.mkdir(parents=True, exist_ok=True)
    SOURCES.write_text(json.dumps(out, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    return out
