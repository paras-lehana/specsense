"""Mine a marketplace spec master for data-driven key priority and real seller-title rows.

Input: a local CSV export (not published), one row per (spec name, spec value, product title, leaf category id,
leaf category name), read by column position. Electric motors and related categories only.

  python -m specsense.data.spec_master stats SPEC_MASTER.csv              # name counts after normalisation
  python -m specsense.data.spec_master names SPEC_MASTER.csv OUT.jsonl     # top names with counts + example values
  python -m specsense.data.spec_master titles SPEC_MASTER.csv OUT.jsonl --n 3000
        # sampled titles with the seller-entered specs whose value is visible in the title (grounded)

Key priority from data: sellers fill the same concept under many names ("no. of poles", "number of poles",
"no of poles", "pole"). Counting how often each name is used, per concept and per category, ranks the names; the
most used name becomes the canonical key and the next ones `also_called`.
"""
from __future__ import annotations

import argparse
import csv
import json
import random
import re
from collections import Counter, defaultdict

_RULES = [(r"\bcolou?r\b", "colour"), (r"\bno\.?\s*of\b", "number of"), (r"\bno\.\s*", "number of "),
          (r"\bnos?\b", "number"), (r"[/_]+", " / "), (r"[^a-z0-9/ %()+.-]+", " ")]


def norm_name(s: str) -> str:
    s = s.strip().lower()
    for a, b in _RULES:
        s = re.sub(a, b, s)
    return re.sub(r"\s+", " ", s).strip(" .")


def rows(path):
    with open(path, encoding="utf-8", errors="replace", newline="") as f:
        r = csv.reader(f)
        next(r)
        for row in r:
            if len(row) >= 5 and row[0].strip() and row[1].strip():
                yield row[0].strip(), row[1].strip(), row[2].strip(), row[4].strip()


def cmd_stats(a):
    raw, normed = Counter(), Counter()
    for k, v, t, c in rows(a.csv):
        raw[k.lower()] += 1
        normed[norm_name(k)] += 1
    tot = sum(normed.values())
    top = normed.most_common()
    cum, cover = 0, {}
    for i, (n, c) in enumerate(top, 1):
        cum += c
        for p in (0.8, 0.9, 0.95):
            if p not in cover and cum / tot >= p:
                cover[p] = i
    print(f"rows {tot}  raw names {len(raw)}  normalised names {len(normed)}  names covering 80/90/95% of rows: {cover}")


def cmd_names(a):
    cnt, vals, cats = Counter(), defaultdict(Counter), defaultdict(Counter)
    for k, v, t, c in rows(a.csv):
        n = norm_name(k)
        cnt[n] += 1
        if len(vals[n]) < 40:
            vals[n][v.lower()[:40]] += 1
        cats[n][c] += 1
    with open(a.out, "w", encoding="utf-8") as f:
        for n, c in cnt.most_common(a.top):
            f.write(json.dumps({"name": n, "count": c, "values": [x for x, _ in vals[n].most_common(5)],
                                "categories": len(cats[n])}, ensure_ascii=False) + "\n")
    print("wrote", a.out)


def _visible(value: str, title: str) -> bool:
    v = re.sub(r"\s+", "", value.lower())
    t = re.sub(r"\s+", "", title.lower())
    return len(v) >= 2 and v in t


def cmd_titles(a):
    by = defaultdict(lambda: {"cat": "", "specs": []})
    for k, v, t, c in rows(a.csv):
        d = by[t]
        d["cat"] = c
        if _visible(v, t) and not any(s[1].lower() == v.lower() for s in d["specs"]):
            d["specs"].append((norm_name(k), v))
    rng = random.Random(11)
    # one title per (category, spec-set) at most, spread over categories
    per_cat = defaultdict(list)
    for t, d in by.items():
        if 2 <= len(t.split()) <= 20:
            per_cat[d["cat"]].append((t, d))
    out, cats = [], list(per_cat)
    rng.shuffle(cats)
    while len(out) < a.n and cats:
        for c in list(cats):
            if not per_cat[c]:
                cats.remove(c)
                continue
            t, d = per_cat[c].pop(rng.randrange(len(per_cat[c])))
            out.append({"title": t, "leaf": c, "seller_specs": d["specs"]})
            if len(out) >= a.n:
                break
    with open(a.out, "w", encoding="utf-8") as f:
        for r in out:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")
    print("wrote", len(out), "titles from", len(per_cat), "categories")


def main():
    ap = argparse.ArgumentParser()
    sp = ap.add_subparsers(dest="cmd", required=True)
    p = sp.add_parser("stats")
    p.add_argument("csv")
    p.set_defaults(f=cmd_stats)
    p = sp.add_parser("names")
    p.add_argument("csv")
    p.add_argument("out")
    p.add_argument("--top", type=int, default=600)
    p.set_defaults(f=cmd_names)
    p = sp.add_parser("titles")
    p.add_argument("csv")
    p.add_argument("out")
    p.add_argument("--n", type=int, default=3000)
    p.set_defaults(f=cmd_titles)
    a = ap.parse_args()
    a.f(a)


if __name__ == "__main__":
    main()
