#!/usr/bin/env python3
"""Fetch NPO subtitles for the series in content/npo/series.yaml.

Episode MIDs come from NPO Start's public JSON (series-seasons -> programs-by-season); subtitles from the POMS
route https://rs.poms.omroep.nl/v1/api/subtitles/<MID> (WebVTT, no key; 404 = no subtitles).

Writes data/raw/npo/episodes.json (manifest) and data/raw/npo/vtt/<MID>.vtt. Everything is cached, including 404s
(data/raw/npo/missing.json), so reruns make no subtitle requests. Standard library + PyYAML only.
"""
import json
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent.parent
RAW = ROOT / "data" / "raw" / "npo"
VTT = RAW / "vtt"
SERIES = ROOT / "content" / "npo" / "series.yaml"
START = "https://npo.nl/start/api/domain"
POMS = "https://rs.poms.omroep.nl/v1/api/subtitles"
HEADERS = {"User-Agent": "Mozilla/5.0 (compatible; oefening-corpus-builder)"}
DELAY = 0.5


def get(url):
    time.sleep(DELAY)
    try:
        with urllib.request.urlopen(urllib.request.Request(url, headers=HEADERS), timeout=30) as r:
            return r.status, r.read()
    except urllib.error.HTTPError as e:
        return e.code, e.read()


def get_json(url):
    status, body = get(url)
    if status != 200:
        raise SystemExit(f"HTTP {status} for {url}")
    return json.loads(body)


def episodes_for(series):
    seasons = get_json(f"{START}/series-seasons?slug={series['slug']}")
    out = []
    for s in sorted(seasons, key=lambda s: int(s["seasonKey"])):
        for e in get_json(f"{START}/programs-by-season?guid={s['guid']}"):
            out.append({
                "mid": e["productId"],
                "show": series["show"],
                "broadcaster": series["broadcaster"],
                "season": int(s["seasonKey"]),
                "episode": int(e["programKey"]) if str(e.get("programKey", "")).isdigit() else None,
                "title": e.get("title"),
                "broadcast": e.get("firstBroadcastDate"),
            })
    return out


def main():
    RAW.mkdir(parents=True, exist_ok=True)
    VTT.mkdir(exist_ok=True)
    missing_file = RAW / "missing.json"
    missing = set(json.loads(missing_file.read_text())) if missing_file.exists() else set()
    manifest = []
    for series in yaml.safe_load(SERIES.read_text(encoding="utf-8")):
        eps = episodes_for(series)
        print(f"{series['show']}: {len(eps)} episodes", flush=True)
        manifest += eps
    fetched = 0
    for e in manifest:
        path = VTT / f"{e['mid']}.vtt"
        if not path.exists() and e["mid"] not in missing:
            status, body = get(f"{POMS}/{e['mid']}")
            if status == 200 and body.startswith(b"WEBVTT"):
                path.write_bytes(body)
                fetched += 1
            elif status == 404:
                missing.add(e["mid"])
            else:
                print(f"  {e['mid']}: unexpected HTTP {status}, will retry next run", file=sys.stderr)
        e["has_subs"] = path.exists()
    missing_file.write_text(json.dumps(sorted(missing)))
    (RAW / "episodes.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"{len(manifest)} episodes, {sum(e['has_subs'] for e in manifest)} with subtitles, {fetched} downloaded this run")
    for show in dict.fromkeys(e["show"] for e in manifest):
        seasons = sorted({e["season"] for e in manifest if e["show"] == show and e["has_subs"]})
        print(f"  {show}: seasons with subtitles {seasons}")


if __name__ == "__main__":
    main()
