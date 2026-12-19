"""Rule-based clean-up of training labels, from the error patterns a critic review found in the gold (v3).

The critic (an agent that re-checked every gold answer of the broad test against the labelling rules) found the
same few mistakes again and again. The training labels come from the same labeller, so the safe, mechanical ones
are fixed here in every training row:
  gsm     a GSM spec marked must -> near (rule 2 lists GSM as near)
  bound   a value written with a bound (min, max, upto, approx, or above, below) marked must -> near (rule 2),
          except purity, which rule 2 keeps must
  repeat  a spec whose value only repeats words of the product name ("material: Nitrile" on "nitrile gloves",
          "vehicle type: Car" on "car tyre") is removed; those words stay in product (rule 7)
  qty     a qty that repeats the pack size, or has no number in it ("bulk order"), is removed (rule 7)
Ranks are renumbered after a change (must, then near, then prefer; order inside a tier kept).
Defaults colours and industrial-brand tiers need product knowledge and are left to the labeller.

usage: python -m specsense.invent.clean_labels IN.jsonl OUT.jsonl     (format v1 rows: id, query, prompt, completion)
"""
from __future__ import annotations

import json
import re
import sys
from collections import Counter

from specsense.schema import TIER_ORDER, dumps

_B = r"(?:min|minimum|max|maximum|upto|up to|approx|approximately|around|or above|and above|or more|or below|below|" \
     r"under|atleast|at least)"
BOUND = re.compile(rf"\d[\d.,]*\s*[a-z%°]*\.?\s*{_B}\b|\b{_B}\s*\d", re.I)  # a bound next to a number
WORDS = re.compile(r"[a-z0-9]+")
NUMWORD = re.compile(r"\d|\b(one|two|three|four|five|six|seven|eight|nine|ten|dozen|hundred|thousand|lakh)\b", re.I)


def _num(s: str) -> str:
    return " ".join(re.findall(r"\d+(?:\.\d+)?", str(s)))


def clean(obj: dict, hits: Counter) -> dict:
    prod = set(WORDS.findall(str(obj.get("product", "")).lower()))
    prod |= {w.rstrip("s") for w in prod}
    specs, changed = [], False
    for s in obj.get("specs") or []:
        s = dict(s)
        key, val = str(s.get("key", "")).lower(), str(s.get("value", ""))
        vw = [w for w in WORDS.findall(val.lower()) if len(w) > 1]
        if vw and all(w in prod or w.rstrip("s") in prod for w in vw):
            hits["repeat"] += 1
            changed = True
            continue
        if s.get("match") == "must" and ("gsm" in key or re.search(r"\bgsm\b", val, re.I)):
            s["match"] = "near"
            hits["gsm"] += 1
            changed = True
        elif s.get("match") == "must" and BOUND.search(val) and not re.search(r"purity|concentration|assay|model|brand|name|series", key):
            s["match"] = "near"
            hits["bound"] += 1
            changed = True
        specs.append(s)
    out = dict(obj)
    q = out.get("qty")
    if q:
        packs = [_num(s.get("value", "")) for s in specs if "pack" in str(s.get("key", "")).lower()]
        if not NUMWORD.search(str(q)) or (_num(q) and _num(q) in packs):
            out.pop("qty")
            hits["qty"] += 1
            changed = True
    if changed:
        specs.sort(key=lambda s: (TIER_ORDER.get(s.get("match"), 3), s.get("rank", 99)))
        for i, s in enumerate(specs, 1):
            s["rank"] = i
        out["specs"] = specs
        hits["rows"] += 1
    return out


def main():
    src, dst = sys.argv[1:3]
    hits = Counter()
    n = 0
    with open(dst, "w", encoding="utf-8") as f:
        for l in open(src, encoding="utf-8"):
            if not l.strip():
                continue
            r = json.loads(l)
            n += 1
            try:
                obj = json.loads(r["completion"])
            except Exception:
                f.write(l if l.endswith("\n") else l + "\n")
                continue
            new = clean(obj, hits)
            if new is not obj:
                r["completion"] = dumps(new)
            f.write(json.dumps(r, ensure_ascii=False) + "\n")
    print(json.dumps({"rows": n, **hits}))


if __name__ == "__main__":
    main()
