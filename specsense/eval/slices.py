"""Per-slice scores: where does a model win or fail? (industry, query style, difficulty, language, tags, seen/unseen)

usage: python -m specsense.eval.slices GOLD.jsonl PRED.jsonl [PRED2.jsonl ...] --by industry [--by style] [--min 8]
  GOLD rows carry metadata fields (industry, style, difficulty, lang, tags, seen). A field holding several
  space-separated tags (tags) puts the row in every tag's slice.
"""
from __future__ import annotations

import argparse
import json
from collections import defaultdict
from pathlib import Path

from specsense.eval.score import load, score

COLS = ["n", "product_lenient", "category_leaf", "value_f1", "key_synonym", "tier_acc", "top1_acc", "must_f1",
        "ungrounded", "key_consistency"]


def groups(gold: dict, field: str) -> dict[str, dict]:
    g = defaultdict(dict)
    for k, r in gold.items():
        v = r.get(field)
        vals = v.split() if field == "tags" and isinstance(v, str) else [v]
        for x in vals:
            if x not in (None, ""):
                g[str(x)][k] = r
    return g


def table(gold: dict, preds: dict[str, dict], field: str, min_n: int) -> str:
    lines = [f"\n### by {field}\n", "| slice | model | " + " | ".join(COLS) + " |", "|" + "---|" * (len(COLS) + 2)]
    for sl, rows in sorted(groups(gold, field).items(), key=lambda kv: -len(kv[1])):
        if len(rows) < min_n:
            continue
        for name, pred in preds.items():
            s = score(rows, pred)
            lines.append(f"| {sl} | {name} | " + " | ".join(str(s.get(c)) for c in COLS) + " |")
    return "\n".join(lines)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("gold")
    ap.add_argument("preds", nargs="+")
    ap.add_argument("--by", action="append", default=[])
    ap.add_argument("--min", type=int, default=8)
    ap.add_argument("--out", default="")
    a = ap.parse_args()
    gold = load(a.gold)
    preds = {Path(p).stem.split(".")[0]: load(p) for p in a.preds}
    md = "".join(table(gold, preds, f, a.min) for f in a.by)
    print(md)
    if a.out:
        Path(a.out).write_text(md, encoding="utf-8")


if __name__ == "__main__":
    main()
