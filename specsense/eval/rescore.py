"""Rescore saved predictions (pred_<model>_<test>.jsonl from a Kaggle eval) against the current gold and scorer.

  python -m specsense.eval.rescore runs/v2/eval/baseline [runs/v2/eval/runD ...] [--gold-dir runs/kaggle_work] [--out scores_local.json]
Prints one table (model x test) so runs from different Kaggle jobs compare on identical gold.
"""
from __future__ import annotations

import argparse
import glob
import json
import os

from specsense.eval.score import load, score

COLS = ["n", "schema_valid", "product_lenient", "category_leaf", "value_f1", "key_synonym", "tier_acc", "top1_acc",
        "must_f1", "ungrounded", "key_consistency", "names_per_key", "syn_precision", "syn_recall"]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("dirs", nargs="+")
    ap.add_argument("--gold-dir", default="runs/kaggle_work")
    ap.add_argument("--tests", default="")
    ap.add_argument("--out", default="")
    ap.add_argument("--slice", default="", help="gold field to group by (industry, lang, seen, tags, batch); tags split on spaces")
    ap.add_argument("--min-n", type=int, default=8, help="smallest slice to print")
    a = ap.parse_args()
    if a.slice:
        return slices(a)
    want = [t for t in a.tests.split(",") if t]
    res = []
    for d in a.dirs:
        for p in sorted(glob.glob(os.path.join(d, "pred_*.jsonl"))):
            model, test = os.path.basename(p)[5:-6].rsplit("_", 1)
            gpath = os.path.join(a.gold_dir, f"test_{test}.jsonl")
            if (want and test not in want) or not os.path.exists(gpath):
                continue
            res.append({"model": model, "test": test, **score(load(gpath), load(p))})
    res.sort(key=lambda r: (r["test"], r["model"]))
    print("| test | model | " + " | ".join(COLS) + " |")
    print("|" + "---|" * (len(COLS) + 2))
    for r in res:
        print(f"| {r['test']} | {r['model']} | " + " | ".join(str(r.get(c)) for c in COLS) + " |")
    if a.out:
        with open(a.out, "w", encoding="utf-8") as f:
            json.dump(res, f, indent=1)


def _groups(gold: dict, field: str) -> dict[str, dict]:
    out: dict[str, dict] = {}
    for gid, g in gold.items():
        vals = str(g.get(field) or "-").split() if field == "tags" else [str(g.get(field) or "-")]
        for v in vals:
            out.setdefault(v, {})[gid] = g
    return out


def slices(a):
    """value_f1 / top1 / must_f1 per slice; one row per slice, one column group per model."""
    want = [t for t in a.tests.split(",") if t]
    by_test: dict[str, dict[str, str]] = {}
    for d in a.dirs:
        for p in sorted(glob.glob(os.path.join(d, "pred_*.jsonl"))):
            model, test = os.path.basename(p)[5:-6].rsplit("_", 1)
            if (not want or test in want) and os.path.exists(os.path.join(a.gold_dir, f"test_{test}.jsonl")):
                by_test.setdefault(test, {})[model] = p
    for test, models in sorted(by_test.items()):
        gold = load(os.path.join(a.gold_dir, f"test_{test}.jsonl"))
        groups = _groups(gold, a.slice)
        names = sorted(models)
        preds = {m: load(p) for m, p in models.items()}
        print(f"\n{test} by {a.slice} (value F1 / top1 / must F1)")
        print("| " + a.slice + " | n | " + " | ".join(names) + " |")
        print("|" + "---|" * (len(names) + 2))
        for v, g in sorted(groups.items(), key=lambda kv: -len(kv[1])):
            if len(g) < a.min_n:
                continue
            cells = []
            for m in names:
                r = score(g, preds[m])
                cells.append(f"{r['value_f1']} / {r['top1_acc']} / {r['must_f1']}")
            print(f"| {v} | {len(g)} | " + " | ".join(cells) + " |")


if __name__ == "__main__":
    main()
