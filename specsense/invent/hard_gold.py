"""Build the SpecSense-Hard gold test set: committee labels + hand corrections after reading all 192 rows.

  python -m specsense.invent.hard_gold runs/v2/hard_gemma.jsonl runs/v2/hard_queries.jsonl --out runs/kaggle_work/test_hard.jsonl

The 192 queries are hand-written (hard_queries.py) to cover the phenomena a broad model must handle: ambiguous units,
implicit specs, two units of one quantity, negation, cue words, colour, certification, application ("for X"),
Hinglish, Devanagari, typos, seller titles, enquiries, bare product heads, part numbers, ranges and long queries.
Gemma-4-31B labelled them with the v2 policy; every row was read, and the fixes below are the ones a reviewer made.
"""
from __future__ import annotations

import argparse
import collections
import json

from specsense.invent.build_v2 import clean_label, to_row
from specsense.schema import parse_output

# id -> list of edits. ("key", old, new, also_called) renames; ("drop", key); ("add", spec, at_rank);
# ("match", key, tier); ("field", name, value).
FIXES = {
    "hard-010": [("key", "capacity", "current rating", ["current", "amperage", "ampere rating"])],
    "hard-012": [("key", "colour", "colour temperature", ["light colour", "cct"])],
    "hard-042": [("key", "capacity", "pack size", ["packing weight", "filling range"]),
                 ("add", {"key": "application", "value": "Namkeen", "match": "must", "also_called": ["suitable for", "usage"]}, 2)],
    "hard-049": [("drop", "brand")],
    "hard-063": [("add", {"key": "application", "value": "Water Treatment", "match": "must", "also_called": ["usage", "end use"]}, 2)],
    "hard-064": [("key", "material", "application", ["suitable for", "fabric"])],
    "hard-125": [("key", "model", "compatible vehicle", ["vehicle model", "car model"])],
    "hard-178": [("field", "city", None)],
    "hard-014": [("key", "colour", "colour temperature", ["light colour", "cct"])],
    "hard-096": [("field", "qty", None)],  # "1 kit" was invented; "for 1 acre" is the coverage spec
}
# Weight or volume of the pack is the spec "pack size" (prefer), not an order quantity (policy rule 7, 18 Dec).
PACK = {"hard-056": "20 Litre", "hard-057": "4 Litre", "hard-058": "1 kg", "hard-060": "50 kg", "hard-061": "2.5 Litre",
        "hard-093": "45 kg", "hard-095": "10 g", "hard-098": "50 kg", "hard-100": "25 kg", "hard-101": "10 kg",
        "hard-102": "15 Litre", "hard-105": "1 kg", "hard-106": "1 Litre", "hard-114": "2 kg", "hard-115": "5 Litre",
        "hard-116": "100 g", "hard-124": "1 Litre", "hard-168": "1 Litre", "hard-186": "10 kg", "hard-187": "15 Litre"}
FIXES["hard-170"] = [("drop", "volume")]
FIXES["hard-171"] = [("drop", "capacity")]
PACK.update({"hard-170": "500 ml", "hard-171": "100 ml"})
for _id, _v in PACK.items():
    FIXES.setdefault(_id, []).extend([
        ("field", "qty", None),
        ("add", {"key": "pack size", "value": _v, "match": "prefer", "also_called": ["packaging size", "pack weight"]}, 99)])


def apply_fixes(label: dict, edits: list) -> dict:
    specs = [dict(s) for s in label["specs"]]
    for e in edits:
        if e[0] == "key":
            for s in specs:
                if s["key"] == e[1]:
                    s["key"], s["also_called"] = e[2], e[3]
        elif e[0] == "drop":
            specs = [s for s in specs if s["key"] != e[1]]
        elif e[0] == "add":
            specs.insert(min(e[2] - 1, len(specs)), dict(e[1]))
        elif e[0] == "match":
            for s in specs:
                if s["key"] == e[1]:
                    s["match"] = e[2]
        elif e[0] == "field":
            if e[2] is None:
                label.pop(e[1], None)
            else:
                label[e[1]] = e[2]
    label["specs"] = [{"rank": i, **{k: v for k, v in s.items() if k != "rank"}} for i, s in enumerate(specs, 1)]
    return label


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("labels")
    ap.add_argument("queries")
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    meta = {r["id"]: r for r in map(json.loads, open(a.queries, encoding="utf-8")) if r}
    stats, rows = collections.Counter(), []
    for line in open(a.labels, encoding="utf-8"):
        r = json.loads(line)
        q = meta[r["id"]]
        raw = r.get("output") or r.get("label")
        obj = parse_output(raw) if isinstance(raw, str) else raw
        lab = clean_label(obj, q["query"], stats, "hard")
        if lab is None:
            stats["dropped"] += 1
            continue
        if r["id"] in FIXES:
            lab = apply_fixes(lab, FIXES[r["id"]])
            stats["fixed"] += 1
        for k in ("qty", "city"):
            if k in lab and not lab[k]:
                lab.pop(k)
        rows.append(to_row(r["id"], q["query"], lab, "hard", {"industry": q["industry"], "tags": q.get("tags", "")}))
    with open(a.out, "w", encoding="utf-8") as f:
        for row in sorted(rows, key=lambda x: x["id"]):
            f.write(json.dumps(row, ensure_ascii=False) + "\n")
    print(json.dumps({"rows": len(rows), **dict(stats)}, indent=1))


if __name__ == "__main__":
    main()
