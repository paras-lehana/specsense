"""Split the natural Hindi/Hinglish invented rows into a held-out test and training rows.

The f_hindi batch is the only source of queries that buyers wrote in Devanagari or Hinglish
themselves (the translated rows are rewrites of English training queries). We hold out a fixed,
language-stratified sample as test_hindi and send the rest, plus the English rows of the batch,
to training.

    python -m specsense.invent.hindi_split runs/v2/label/part3_canon.jsonl \
        --test runs/kaggle_work/test_hindi.jsonl --train runs/v2/label/part3_train.jsonl --hi 90 --hinglish 30
"""
from __future__ import annotations

import argparse
import json
import random
from collections import Counter

# Gold fixes found by reading every test row (2026-12-18). id -> (op, ...).
DROP = {"inv-f_hindi-04314"}  # crop-insurance claim form: not a product search
FIX_SPECS = {
    # "heavy duty steel frame ... 24x7 operation": one key per attribute
    "inv-f_hindi-04042": lambda sp: [s if s["value"] != "24x7" else {**s, "key": "operation", "match": "near"} for s in sp],
    # "kurti set for ladies": the gender is stated
    "inv-f_hindi-04262": lambda sp: sp + [{"key": "gender", "value": "Women", "match": "must"}],
    # "डबल डी मॉडल" is a double-die machine, not a model number
    "inv-f_hindi-04048": lambda sp: [{**s, "key": "die type", "value": "Double Die"} if s["key"] == "model number" else s for s in sp],
}


def fix(r: dict) -> dict:
    if r["id"] not in FIX_SPECS:
        return r
    lab = json.loads(r["completion"])
    specs = FIX_SPECS[r["id"]](lab["specs"])
    lab["specs"] = [{"rank": i + 1, **{k: v for k, v in s.items() if k != "rank"}} for i, s in enumerate(specs)]
    return {**r, "completion": json.dumps(lab, ensure_ascii=False), "gold_fixed": True}


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("rows")
    p.add_argument("--test", required=True)
    p.add_argument("--train", required=True)
    p.add_argument("--hi", type=int, default=90)
    p.add_argument("--hinglish", type=int, default=30)
    p.add_argument("--seed", type=int, default=7)
    a = p.parse_args()

    rows = [json.loads(l) for l in open(a.rows, encoding="utf-8")]
    rng = random.Random(a.seed)
    test_ids: set[str] = set()
    for lang, n in (("hi", a.hi), ("hinglish", a.hinglish)):
        pool = sorted((r for r in rows if r.get("lang") == lang), key=lambda r: r["id"])
        rng.shuffle(pool)
        test_ids.update(r["id"] for r in pool[:n])
    test = [fix(r) for r in rows if r["id"] in test_ids and r["id"] not in DROP]
    train = [r for r in rows if r["id"] not in test_ids]
    for path, part in ((a.test, test), (a.train, train)):
        with open(path, "w", encoding="utf-8") as f:
            for r in part:
                f.write(json.dumps(r, ensure_ascii=False) + "\n")
    print(json.dumps({"test": len(test), "train": len(train),
                      "test_lang": Counter(r.get("lang") for r in test),
                      "train_lang": Counter(r.get("lang") for r in train)}, indent=1))


if __name__ == "__main__":
    main()
