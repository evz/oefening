#!/usr/bin/env python3
"""Turn the downloaded WebVTT files into data/private/npo_corpus.jsonl: one cleaned sentence per row.

Cleaning (counts of what was dropped are printed):
  - the "888" page marker, the TT888 credit cue, all-caps sound captions (SPANNENDE MUZIEK), song lyrics
    (cues labelled "MUZIEK VAN ..."), stage directions
  - "SPEAKER:" labels are cut off and kept in `speaker` (off-screen voices and some character names)
  - cue line wraps are joined; "(!)" / "(?)" become "!" / "?"; missing spaces after punctuation are restored
  - cues are split into sentences; a sentence continued in the next cue (no final punctuation, next cue starts
    lowercase, gap < 1.5 s) is joined, so "Dus dat-ie daar dood lag / van het restaurant..." is one row
Rows carry prev/next ids for dialogue context. Tags are added later by tag_corpus.py.
"""
import json
import re
from collections import Counter

from common import CORPUS, PRIV, RAW, TOKEN

HEADERS_GAP = 1.5  # seconds: do not join a continuation across a longer silence
ABBREV = {"mr", "mevr", "dhr", "dr", "ca", "bijv", "enz", "nr", "st", "prof", "ing", "drs", "mw", "jr", "sr", "vs", "evt", "m.b.t"}
LABEL = re.compile(r"^([A-ZÉËÏ][A-ZÉËÏ0-9 .\-']{1,40}?):\s*(.*)$")
TIME = re.compile(r"(\d+):(\d\d):(\d\d)\.(\d+) --> (\d+):(\d\d):(\d\d)\.(\d+)")
SPLIT = re.compile(r"(?<=[.?!…])\s+(?=[\"'“‘(¿¡]?[A-ZÀ-ÝÉ0-9])")


def secs(h, m, s, ms):
    return int(h) * 3600 + int(m) * 60 + int(s) + int(ms) / 1000


def parse_vtt(text):
    """-> list of (cue number, start seconds, end seconds, text with line wraps joined)."""
    cues = []
    for block in text.replace("\r", "").split("\n\n"):
        lines = block.strip().split("\n")
        if len(lines) < 3 or not lines[0].strip().isdigit():
            continue
        m = TIME.match(lines[1])
        if m:
            g = m.groups()
            cues.append((int(lines[0]), secs(*g[:4]), secs(*g[4:]), " ".join(l.strip() for l in lines[2:])))
    return cues


def fmt(t):
    return f"{int(t // 3600):02d}:{int(t % 3600 // 60):02d}:{int(t % 60):02d}"


def normalize(text):
    text = re.sub(r"\(([!?])\)", r"\1", text)
    text = re.sub(r"\s+", " ", text).strip()
    text = re.sub(r"([a-zà-ÿ]{2,}[.?!])([A-ZÀ-Ý])", r"\1 \2", text)  # "zijn.Niet" -> "zijn. Niet"
    text = re.sub(r"([a-zà-ÿ]{2,},)([A-Za-zÀ-ÿ])", r"\1 \2", text)  # "Collega's,hier" -> "Collega's, hier"
    return text


def sentences(text):
    parts, last = [], 0
    for m in SPLIT.finditer(text):
        before = text[last:m.start()]
        word = re.findall(r"[\w.]+", before)[-1].rstrip(".").lower() if re.findall(r"[\w.]+", before) else ""
        if word in ABBREV and text[m.start() - 1] == ".":
            continue
        parts.append(before)
        last = m.end()
    parts.append(text[last:])
    return [p.strip() for p in parts if p.strip()]


def is_terminal(s):
    return s[-1] in ".?!" and not s.endswith("...") and not s.endswith("…") or s.endswith(("?!", "!?"))


def episode_rows(mid, ep, stats):
    cues = parse_vtt((RAW / "vtt" / f"{mid}.vtt").read_text(encoding="utf-8"))
    rows = []  # {text, cue, k, t, end, speaker}
    pending = None  # an unfinished sentence that may continue in the next cue

    def flush():
        nonlocal pending
        if pending:
            rows.append(pending)
            pending = None

    for number, start, end, raw in cues:
        stats["cues"] += 1
        text = normalize(raw)
        if text == "888" or "TT888" in text or "tt888" in text:
            stats["dropped: tt888 marker/credit"] += 1
            continue
        speaker = None
        m = LABEL.match(text)
        if m:
            speaker, text = m.group(1).strip(), m.group(2).strip()
            if speaker.startswith("MUZIEK") or speaker.startswith("LIED"):
                stats["dropped: song lyrics"] += 1
                flush()
                continue
        if not text:
            stats["dropped: empty"] += 1
            continue
        if text.upper() == text and not re.search(r"[.?!]$", text):
            stats["dropped: all-caps caption"] += 1
            flush()
            continue
        for k, sent in enumerate(sentences(text)):
            if sent.upper() == sent and sent[-1] not in ".?!" and len(re.findall(r"[A-ZÉËÏ]", sent)) >= 3:
                stats["dropped: all-caps caption inside cue"] += 1  # "Danneels. GLASGERINKEL"
                continue
            if k == 0 and pending and sent[0].islower() and start - pending["end"] < HEADERS_GAP:
                pending["text"] = pending["text"].rstrip(".…") .rstrip() + " " + sent
                pending["end"] = end
                stats["joined across cues"] += 1
                if is_terminal(pending["text"]):
                    flush()
                continue
            flush()
            row = {"text": sent, "cue": number, "k": k, "t": start, "end": end, "speaker": speaker if k == 0 else None}
            if is_terminal(sent):
                rows.append(row)
            else:
                pending = row
        # an unfinished sentence stays pending only until the next cue decides
    flush()
    out = []
    for i, r in enumerate(rows):
        rid = f"npo:{mid}:{r['cue']}" + (f".{r['k']}" if r["k"] else "")
        out.append({
            "id": rid, "text": r["text"], "mid": mid, "show": ep["show"], "season": ep["season"],
            "episode": ep["episode"], "episode_title": ep["title"], "t": fmt(r["t"]),
            "speaker": r["speaker"].title() if r["speaker"] else None,
            "prev": None, "next": None, "tags": [],
        })
    for a, b in zip(out, out[1:]):
        a["next"], b["prev"] = b["id"], a["id"]
    stats["utterances"] += len(out)
    return out


def main():
    PRIV.mkdir(parents=True, exist_ok=True)
    episodes = [e for e in json.loads((RAW / "episodes.json").read_text(encoding="utf-8")) if e["has_subs"]]
    stats = Counter()
    seen = set()
    with CORPUS.open("w", encoding="utf-8") as f:
        for ep in episodes:
            for row in episode_rows(ep["mid"], ep, stats):
                if row["id"] in seen:
                    continue
                seen.add(row["id"])
                f.write(json.dumps(row, ensure_ascii=False) + "\n")
    print(f"{len(episodes)} episodes")
    for k, v in sorted(stats.items(), key=lambda kv: -kv[1]):
        print(f"  {k:32}{v:8}")
    print(f"-> {CORPUS}")


if __name__ == "__main__":
    main()
