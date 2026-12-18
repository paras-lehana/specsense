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
        "must_f1", "ungrounded", "key_consistency", "names_per_key"]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("dirs", nargs="+")
    ap.add_argument("--gold-dir", default="runs/kaggle_work")
    ap.add_argument("--tests", default="")
    ap.add_argument("--out", default="")
    a = ap.parse_args()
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


if __name__ == "__main__":
    main()
